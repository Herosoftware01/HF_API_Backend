"""Send the unit wise live report images that are due (LiveReportAuto).

Run every minute by the Windows task made with register_live_report_task.ps1.
    manage.py send_live_report
    manage.py send_live_report --dry-run D:\\somewhere   (only saves the images)
"""
from datetime import datetime, timedelta
from pathlib import Path

import requests
from django.core.management.base import BaseCommand
from django.db import IntegrityError, transaction
from django.db.models import F

from production_live_scan.live_report_image import load_completed_bundles, load_unit, render_unit, shift_for
from production_live_scan.models import LiveReportAuto, LiveReportAutoLog
from qcapp.models import Unit

SEND_URL = "https://ws.herofashion.com/send/"
LATE_LIMIT = timedelta(minutes=30)  # a send missed by more than this is skipped for the day
MAX_ATTEMPTS = 3


def unit_image(unit, moment):
    """PNG of the unit, or None when no line has data."""
    shift, day = shift_for(moment), moment.date()
    groups = load_unit(unit.id, day, shift)
    if not groups:
        return None
    return render_unit(unit.name, groups, load_completed_bundles(unit.id, day, shift), day, shift, moment)


def send_image(group_id, unit_name, image):
    response = requests.post(
        SEND_URL,
        data={"groupId": group_id, "message": unit_name},
        files={"file": (f"{unit_name}.png", image, "image/png")},
        timeout=(10, 120),
        allow_redirects=False,  # a redirected POST would turn into a GET and send nothing
    )
    detail = f"{response.status_code} {response.text[:300]}"
    if not 200 <= response.status_code < 300:
        raise RuntimeError(detail)
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict) and (body.get("success") is False or body.get("error")):
        raise RuntimeError(detail)
    return detail


def claim(report, unit, scheduled_for):
    """The log row if this run must send the unit, else None."""
    key = {"report": report, "unit_id": unit.id, "scheduled_for": scheduled_for}
    try:
        with transaction.atomic():
            return LiveReportAutoLog.objects.create(unit_name=unit.name, **key)
    except IntegrityError:
        pass
    retry = LiveReportAutoLog.objects.filter(status="failed", attempts__lt=MAX_ATTEMPTS, **key)
    if retry.update(status="sending", attempts=F("attempts") + 1):
        return LiveReportAutoLog.objects.get(**key)
    return None


class Command(BaseCommand):
    help = "Send the due LiveReportAuto reports as one image per unit"

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", metavar="FOLDER", help="save the images of every unit now, send nothing")

    def handle(self, *args, **options):
        if options["dry_run"]:
            return self.dry_run(Path(options["dry_run"]))

        now = datetime.now()
        for report in LiveReportAuto.objects.filter(report_name="live_report", active=True):
            # Yesterday too: a 23:50 report may still be due just after midnight.
            for day in (now.date() - timedelta(days=1), now.date()):
                scheduled_for = datetime.combine(day, report.time)
                if timedelta(0) <= now - scheduled_for <= LATE_LIMIT:
                    self.send_report(report, scheduled_for)

    def send_report(self, report, scheduled_for):
        group_id = (report.group_id or "").strip()
        if not group_id:
            self.stderr.write(f"LiveReportAuto {report.id}: group_id is empty")
            return
        for unit in Unit.objects.order_by("id"):
            log = claim(report, unit, scheduled_for)
            if log is None:
                continue
            try:
                # After midnight a late report still shows its own day
                now = datetime.now()
                moment = now if now.date() == scheduled_for.date() else scheduled_for
                image = unit_image(unit, moment)
                if image is None:
                    log.status = "no_data"
                else:
                    log.detail = send_image(group_id, unit.name, image)
                    log.status = "sent"
            except requests.ReadTimeout as error:
                # The server may have sent it: do not repeat
                log.status, log.detail = "unknown", str(error)[:500]
            except Exception as error:  # one unit must not stop the others
                log.status, log.detail = "failed", f"{type(error).__name__}: {error}"[:500]
            log.save()
            self.stdout.write(f"{scheduled_for:%d-%m-%Y %H:%M} {unit.name}: {log.status} {log.detail}")

    def dry_run(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        for unit in Unit.objects.order_by("id"):
            image = unit_image(unit, datetime.now())
            if image:
                (folder / f"{unit.name}.png").write_bytes(image)
            self.stdout.write(f"{unit.name}: {'saved' if image else 'no data'}")
