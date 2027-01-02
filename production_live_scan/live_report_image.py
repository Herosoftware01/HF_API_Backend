"""PNG of the Sewing Hourly Report (all lines of one unit) for the automatic send.

The rows come from the same views the page uses. The calculations mirror
Frontend/src/components/production/reports/Sewing_live_report.jsx (Cum Tgt, Bal,
Wrk Mins, Eff %, merges, row colours): change both together.
"""
import io
import json
import re
from datetime import datetime, time, timedelta

from django.test import RequestFactory
from PIL import Image, ImageDraw, ImageFont

from qcapp.models import Line
from qcapp.views import get_allocate_live, get_completed_bundles

# (number, start, end) as shown on the page
DAY_SLOTS = [
    (1, "8.30", "9.30"), (2, "9.30", "10.30"), (3, "10.30", "11.45"), (4, "11.45", "12.45"),
    (5, "13.30", "14.30"), (6, "14.30", "15.30"), (7, "15.30", "16.30"), (8, "16.30", "17.30"),
    (9, "17.45", "18.45"), (10, "18.45", "20.00"),
]
NIGHT_SLOTS = [
    (1, "20.48", "21.30"), (2, "21.30", "22.30"), (3, "22.30", "23.30"), (4, "0.00", "1.00"),
    (5, "1.00", "2.00"), (6, "2.00", "3.00"), (7, "3.00", "4.00"), (8, "4.00", "5.00"),
    (9, "5.00", "6.00"), (10, "6.00", "7.00"), (11, "7.00", "8.00"),
]


# ---------------------------------------------------------------- data

def shift_for(moment):
    """Before the day shift starts (08:30) the report is last night's shift."""
    return "night" if moment.time() < time(8, 30) else "day"


def _call(view, **params):
    response = view(RequestFactory().get("/", params))
    if response.status_code != 200:
        raise RuntimeError(f"{view.__name__} returned {response.status_code}")
    return json.loads(response.content)


def load_unit(unit_id, report_day, shift):
    """[(line number, rows)] of the lines that have data."""
    groups = []
    for line in Line.objects.filter(unit_id=unit_id).order_by("line_number"):
        rows = _call(get_allocate_live, unit=unit_id, line=line.id, date=report_day.isoformat(), shift=shift)
        if rows:
            groups.append((line.line_number, sorted(rows, key=_sort_key)))
    return groups


def load_completed_bundles(unit_id, report_day, shift):
    return _call(get_completed_bundles, unit=unit_id, date=report_day.isoformat(), shift=shift)


# ---------------------------------------------------------------- calculations

def _text(value):
    return str(value if value is not None else "").strip()


def _norm(value):
    return _text(value).lower()


def _num(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _natural(value):
    return [(0, int(part), "") if part.isdecimal() else (1, 0, part)
            for part in re.split(r"(\d+)", _norm(value)) if part]


def _sort_key(row):
    return _natural(row.get("jobno")), _natural(row.get("seq"))


def _pieces(row):
    return int(sum(_num(p) for p in row.get("hours") or []))


def _slot_pieces(row, number):
    hours = row.get("hours") or []
    return int(_num(hours[number - 1])) if number <= len(hours) else 0


def _is_offline(row, number):
    flags = row.get("offline_slots") or []
    return number <= len(flags) and bool(flags[number - 1])


def _started_slots(slots, report_day, shift, moment):
    started = set()
    for number, start, _end in slots:
        hour, minute = map(int, start.split("."))
        # The night shift starts on the evening before the report date.
        day = report_day - timedelta(days=1) if shift == "night" and hour >= 12 else report_day
        if datetime.combine(day, time(hour, minute)) <= moment:
            started.add(number)
    return started


def _cum_target(row, started):
    target = _num(row.get("target"))
    if target <= 0:
        return None
    first = int(_num(row.get("allocation_slot")))
    online = [n for n in started if n >= first and (not _is_offline(row, n) or _slot_pieces(row, n) > 0)]
    return int(len(online) * target)


def _work_minutes(row):
    smv = {_norm(s.get("seq")): _num(s.get("w_sec")) for s in row.get("sam_time") or []}
    only = next(iter(smv.values())) if len(smv) == 1 else None
    scans = [scan for slot in row.get("hour_bundles") or [] for scan in slot]
    minutes = 0.0
    if scans:
        for scan in scans:
            minutes += _num(scan.get("pc")) * smv.get(_norm(scan.get("process")), only or 0) * 1.15
    elif only is not None:
        minutes = _pieces(row) * only * 1.15
    return round(minutes, 2) if minutes > 0 else None


def _efficiency(row):
    online = _num(row.get("online_minutes"))
    return (_work_minutes(row) or 0) / online * 100 if online > 0 else None


def _is_online(row):
    log = row.get("status_log") or []
    return row.get("status") is True and (not log or log[-1]["status"] == "Online")


def _manpower(rows):
    return len({_text(r.get("emp_code")) for r in rows} - {""})


def _summary(rows, bundles):
    """Manpower, target and Eff % of all jobs of the unit (page: "All Jobs")."""
    jobs = {}
    for row in rows:
        job = _norm(row.get("jobno"))
        if job:
            entry = jobs.setdefault(job, {"emps": set(), "sam": {}})
            entry["emps"].add(_text(row.get("emp_code")))
            entry["sam"][_norm(row.get("top_bottom"))] = _num(row.get("job_sam"))
    target = output = 0
    for job, entry in jobs.items():
        sam = sum(entry["sam"].values())
        if sam <= 0:
            continue
        target += len(entry["emps"] - {""}) * 615 * 0.75 / sam
        # Top and bottom make one garment: the smaller one counts.
        output += min(
            sum(_num(b["pc"]) for b in bundles if _norm(b["job_no"]) == job and _norm(b["top_bottom"]) == tb)
            for tb in entry["sam"]
        )
    return _manpower(rows), round(target) if target else None, output / target * 100 if target else None


def _spans(rows, same):
    """Length of each run of matching neighbours at its first row, 0 elsewhere."""
    spans = [0] * len(rows)
    first = 0
    for i in range(len(rows)):
        if i and not same(rows[first], rows[i]):
            first = i
        spans[first] += 1
    return spans


# ---------------------------------------------------------------- drawing

INK, GRID = "#1e293b", "#94a3b8"
ROW_H, LINE_H, HEAD_H, GAP_H, PAD = 42, 19, 66, 8, 16


def _font(size, bold=False):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)


def _row_colour(eff):
    if eff is None:
        return "#ffffff"
    if eff > 100:
        return "#fcd34d"
    if eff > 70:
        return "#bbf7d0"
    if eff > 50:
        return "#fef08a"
    return "#fee2e2"


def _clock(value):
    hour, minute = value.split(".")
    return f"{int(hour) % 12 or 12}.{minute}"


def _duration(minutes):
    hours, mins = divmod(int(_num(minutes)), 60)
    return f"{hours}h {mins:02d}m" if hours else f"{mins}m"


def _wrap(text, font, width):
    lines = []
    for word in _text(text).split():
        if lines and font.getlength(f"{lines[-1]} {word}") <= width:
            lines[-1] += f" {word}"
            continue
        # Break a word that is wider than the cell
        while font.getlength(word) > width and len(word) > 1:
            cut = next(n for n in range(len(word) - 1, 0, -1) if n == 1 or font.getlength(word[:n]) <= width)
            lines.append(word[:cut])
            word = word[cut:]
        lines.append(word)
    return lines


def render_unit(unit_name, groups, bundles, report_day, shift, moment):
    slots = NIGHT_SLOTS if shift == "night" else DAY_SLOTS
    started = _started_slots(slots, report_day, shift, moment)
    normal, bold, small = _font(15), _font(15, True), _font(12, True)

    columns = [("S.NO", 48), ("EMP ID / A.TIME", 145), ("NAME", 165), ("JOB NO", 95), ("OPERATION", 240),
               ("TARGET", 66)]
    columns += [(slot, 54) for slot in slots]
    columns += [("TOTAL", 60), ("CUM TGT", 60), ("BAL", 60), ("WRK MINS", 74), ("EFF %", 70)]
    xs = [PAD]
    for _label, width in columns:
        xs.append(xs[-1] + width)
    first_slot, first_total = 6, 6 + len(slots)

    # Layout: merges and row heights of each line
    layouts = []
    for line_number, rows in groups:
        name_spans = _spans(rows, lambda a, b: _text(a["name"]) == _text(b["name"])
                            and _text(a["jobno"]) == _text(b["jobno"]))
        op_spans = _spans(rows, lambda a, b: _text(a["jobno"]) == _text(b["jobno"])
                          and _text(a["seq"]) == _text(b["seq"]))
        heights = [ROW_H] * len(rows)
        for spans, col, key in ((name_spans, 2, "name"), (op_spans, 3, "jobno"), (op_spans, 4, "seq")):
            for i, span in enumerate(spans):
                if span:
                    need = len(_wrap(rows[i][key], normal, columns[col][1] - 10)) * LINE_H + 8
                    missing = need - sum(heights[i:i + span])
                    if missing > 0:
                        heights[i + span - 1] += missing
        gaps = [i + 1 < len(rows) and _text(rows[i]["jobno"]) != _text(rows[i + 1]["jobno"])
                for i in range(len(rows))]
        layouts.append((line_number, rows, name_spans, op_spans, heights, gaps))

    top = 112
    height = top + HEAD_H + PAD + sum(32 + sum(la[4]) + GAP_H * sum(la[5]) for la in layouts)
    image = Image.new("RGB", (xs[-1] + PAD, height), "white")
    draw = ImageDraw.Draw(image)

    def cell(col, y, h, lines=(), fill="#ffffff", font=normal, colour=INK, left=False, last=None):
        x0, x1 = xs[col], xs[(col if last is None else last) + 1]
        draw.rectangle((x0, y, x1, y + h), fill=fill, outline=GRID)
        step = font.size + 4
        ty = y + h / 2 - step * (len(lines) - 1) / 2
        for text in lines:
            if left:
                draw.text((x0 + 6, ty), text, font=font, fill=colour, anchor="lm")
            else:
                draw.text(((x0 + x1) / 2, ty), text, font=font, fill=colour, anchor="mm")
            ty += step

    # Title and totals
    middle = image.width / 2
    draw.text((PAD, 32), f"UNIT: {unit_name}", font=_font(24, True), fill=INK, anchor="lm")
    draw.text((middle, 32), "SEWING HOURLY REPORT", font=_font(28, True), fill="#4338ca", anchor="mm")
    stamp = f"{report_day:%d/%m/%Y}  {moment:%I:%M %p}" + ("  NIGHT" if shift == "night" else "")
    draw.text((image.width - PAD, 32), stamp, font=_font(20, True), fill=INK, anchor="rm")
    manpower, target, eff = _summary([r for _n, rows in groups for r in rows], bundles)
    totals = (f"MANPOWER: {manpower}      TARGET: {'-' if target is None else target}"
              f"      EFF: {'-' if eff is None else f'{eff:.1f}%'}")
    draw.text((middle, 68), totals, font=_font(20, True), fill="#065f46", anchor="mm")
    draw.text((PAD, 96), "X - before allocation   |   - offline", font=small, fill="#64748b", anchor="lm")

    # Column headings
    for col, (label, width) in enumerate(columns):
        if isinstance(label, tuple):
            cell(col, top, HEAD_H, fill="#f1f5f9")
            cx = (xs[col] + xs[col + 1]) / 2
            draw.text((cx, top + 16), str(label[0]), font=bold, fill=INK, anchor="mm")
            draw.text((cx, top + 36), f"{_clock(label[1])}-", font=small, fill="#047857", anchor="mm")
            draw.text((cx, top + 52), _clock(label[2]), font=small, fill="#047857", anchor="mm")
        else:
            cell(col, top, HEAD_H, _wrap(label, small, width - 6), "#f1f5f9", small)

    y = top + HEAD_H
    for line_number, rows, name_spans, op_spans, heights, gaps in layouts:
        cell(0, y, 32, [f"LINE {line_number}     Manpower: {_manpower(rows)}"], "#e0e7ff", bold, "#3730a3",
             left=True, last=len(columns) - 1)
        y += 32
        for i, row in enumerate(rows):
            h, eff = heights[i], _efficiency(row)
            fill = _row_colour(eff)
            target = _num(row.get("target"))

            cell(0, y, h, [f"   {i + 1}"], fill, bold)
            cy = y + h / 2
            draw.ellipse((xs[0] + 6, cy - 4, xs[0] + 14, cy + 4), fill="#10b981" if _is_online(row) else "#f43f5e")

            cell(1, y, h, fill=fill)
            draw.text((xs[1] + 6, cy - 9), _text(row.get("emp_code")), font=bold, fill=INK, anchor="lm")
            draw.text((xs[2] - 6, cy - 9), _text(row.get("allocation_time")), font=small, fill="#065f46", anchor="rm")
            draw.text((xs[2] - 6, cy + 10), f"Online {_duration(row.get('online_minutes'))}", font=small,
                      fill="#0369a1", anchor="rm")

            if name_spans[i]:
                cell(2, y, sum(heights[i:i + name_spans[i]]), _wrap(row["name"], normal, columns[2][1] - 10),
                     fill, left=True)
            if op_spans[i]:
                block = sum(heights[i:i + op_spans[i]])
                cell(3, y, block, _wrap(row["jobno"], normal, columns[3][1] - 10), fill)
                cell(4, y, block, _wrap(row["seq"], normal, columns[4][1] - 10), fill, left=True)
                cell(5, y, block, [f"{target:g}"] if target else [], fill, bold)

            for k, (number, _start, _end) in enumerate(slots):
                pieces = _slot_pieces(row, number)
                text, colour = str(pieces), INK
                if number not in started:
                    text = ""
                elif number < int(_num(row.get("allocation_slot"))):
                    text, colour = "X", "#e11d48"
                elif pieces > 0:
                    colour = "#be123c" if pieces < target else "#059669" if pieces > target else "#1d4ed8"
                elif _is_offline(row, number):
                    text, colour = "-", "#64748b"
                cell(first_slot + k, y, h, [text], fill, bold, colour)

            total, cum, work = _pieces(row), _cum_target(row, started), _work_minutes(row)
            balance = None if cum is None else total - cum
            for k, (value, colour) in enumerate((
                (total or "", INK),
                ("" if cum is None else cum, "#92400e"),
                ("" if balance is None else balance, "#be123c" if (balance or 0) < 0 else "#047857"),
                ("" if work is None else f"{work:g}", "#075985"),
                ("" if eff is None else f"{eff:.1f}%", "#5b21b6"),
            )):
                cell(first_total + k, y, h, [str(value)], fill, bold, colour)
            y += h
            if gaps[i]:
                draw.rectangle((xs[0], y, xs[-1], y + GAP_H), fill="#cbd5e1")
                y += GAP_H

    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()
