from django.shortcuts import render
from .models import TxNotification,TmpPrdprn
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from PIL import Image
import json
import tempfile
import subprocess
import os
import io


def ws_attendance(request):
    if request.method == 'GET':
        data = TxNotification.objects.using('mssql1').exclude(wunit='Service')

        return JsonResponse({
            'status': 'success',
            'data': list(data.values())
        })

    return JsonResponse({
        'status': 'error',
        'message': 'check views.py function ws_attandence'
    }, status=405)


def liveprdn(request):
    data = TmpPrdprn.objects.using('demo').all()
    print("Total records in TmpPrdprn:", data.count())  # Debug: Check total records
    response_data = []
    for rec in data:    
        response_data.append({
            "rowno": rec.rowno,
            "unit": rec.unit,
            "jobno": rec.jobno,
            "tb": rec.tb,
            "color": rec.clr,
            "ordqty": rec.ordqty,
            "cutqtyqty": rec.cutqtyqty,
            "allotqty": rec.allotqty,
            "bc": rec.bc,
            "oth": rec.oth,
            "sew": rec.sew,
            "singer": rec.singer,
            "che": rec.che,
            "fc": rec.fc,
            "irn": rec.irn,
            "pack": rec.pack,
            "mist": rec.mist,
            "rejqty": rec.rejqty,
            "o_finaldelvdate": rec.o_finaldelvdate,
            "o_merch": rec.o_merch,
            "o_styledesc": rec.o_styledesc,
            "buyer": rec.buyer,
            "img": rec.img,
            "tbpic": (
                f"https://app.herofashion.com/order_image/"
                f"{str(rec.tbpic).replace(chr(92), '/').split('/')[-1]}"
                if rec.tbpic else ""
            )
        })
    return JsonResponse(response_data, safe=False)


@csrf_exempt
def html_to_image(request):

    # Only allow POST
    if request.method != "POST":
        return JsonResponse(
            {
                "status": False,
                "error": "Only POST method is allowed"
            },
            status=405
        )

    # Check request body
    if not request.body:
        return JsonResponse(
            {
                "status": False,
                "error": "Request body is empty"
            },
            status=400
        )

    # Parse JSON
    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError as e:
        return JsonResponse(
            {
                "status": False,
                "error": "Invalid JSON",
                "details": str(e)
            },
            status=400
        )

    # Get HTML
    html_content = data.get("html")

    if not html_content:
        return JsonResponse(
            {
                "status": False,
                "error": "html field is required"
            },
            status=400
        )

    # wkhtmltoimage path
    wkhtmltoimage = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltoimage.exe"

    if not os.path.exists(wkhtmltoimage):
        return JsonResponse(
            {
                "status": False,
                "error": "wkhtmltoimage.exe not found",
                "path": wkhtmltoimage
            },
            status=500
        )

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            html_file = os.path.join(temp_dir, "input.html")
            png_file = os.path.join(temp_dir, "output.png")

            # Write HTML file
            with open(
                html_file,
                "w",
                encoding="utf-8"
            ) as f:
                f.write(html_content)

            result = subprocess.run(
                [
                    wkhtmltoimage,
                    "--format", "png",
                    "--quality", "100",
                    "--zoom", "2",
                    "--width", "1920",
                    "--disable-smart-width",
                    "--enable-local-file-access",
                    html_file,
                    png_file
                ],
                capture_output=True,
                text=True,
                check=False
            )

            # Check wkhtmltoimage error
            if result.returncode != 0:

                return JsonResponse(
                    {
                        "status": False,
                        "error": "HTML to image conversion failed",
                        "details": result.stderr.strip()
                    },
                    status=500
                )

            # Check generated PNG
            if not os.path.exists(png_file):

                return JsonResponse(
                    {
                        "status": False,
                        "error": "PNG file was not generated"
                    },
                    status=500
                )

            # Open image
            with Image.open(png_file) as img:

                output = io.BytesIO()

                img.save(
                    output,
                    format="PNG",
                    optimize=True,
                    compress_level=9
                )

                image_data = output.getvalue()

            # Image size
            size_mb = len(image_data) / (1024 * 1024)

            if size_mb > 5:

                return JsonResponse(
                    {
                        "status": False,
                        "error": "Image size exceeds 5 MB",
                        "size_mb": round(size_mb, 2)
                    },
                    status=400
                )

        # Return PNG
        response = HttpResponse(
            image_data,
            content_type="image/png"
        )

        response["Content-Disposition"] = 'inline; filename="output.png"'

        return response

    except Exception as e:

        return JsonResponse(
            {
                "status": False,
                "error": "Internal server error",
                "details": str(e)
            },
            status=500
        )


@csrf_exempt
def html_to_pdf(request):

    # Only allow POST
    if request.method != "POST":
        return JsonResponse(
            {
                "status": False,
                "error": "Only POST method is allowed"
            },
            status=405
        )

    # Check request body
    if not request.body:
        return JsonResponse(
            {
                "status": False,
                "error": "Request body is empty"
            },
            status=400
        )

    # Parse JSON
    try:
        data = json.loads(request.body.decode("utf-8"))

    except json.JSONDecodeError as e:
        return JsonResponse(
            {
                "status": False,
                "error": "Invalid JSON",
                "details": str(e)
            },
            status=400
        )

    # Get HTML
    html_content = data.get("html")

    if not isinstance(html_content, str) or not html_content.strip():
        return JsonResponse(
            {
                "status": False,
                "error": "html field is required"
            },
            status=400
        )

    # wkhtmltopdf path
    wkhtmltopdf = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"

    if not os.path.exists(wkhtmltopdf):
        return JsonResponse(
            {
                "status": False,
                "error": "wkhtmltopdf.exe not found",
                "path": wkhtmltopdf
            },
            status=500
        )

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            html_file = os.path.join(temp_dir, "input.html")
            pdf_file = os.path.join(temp_dir, "output.pdf")

            # Write HTML file
            with open(
                html_file,
                "w",
                encoding="utf-8"
            ) as f:
                f.write(html_content)

            # Convert HTML -> PDF
            # result = subprocess.run(
            #     [
            #         wkhtmltopdf,
            #         "--page-size", "A4",
            #         "--orientation", "Portrait",
            #         "--margin-top", "10mm",
            #         "--margin-bottom", "10mm",
            #         "--margin-left", "10mm",
            #         "--margin-right", "10mm",
            #         "--encoding", "UTF-8",
            #         "--enable-local-file-access",
            #         "--print-media-type",
            #         html_file,
            #         pdf_file
            #     ],
            #     capture_output=True,
            #     text=True,
            #     check=False,
            #     timeout=60
            # )

            result = subprocess.run(
                [
                    wkhtmltopdf,
                    "--page-size", "A4",
                    "--orientation", "Portrait",

                    "--margin-top", "5mm",
                    "--margin-bottom", "5mm",
                    "--margin-left", "5mm",
                    "--margin-right", "5mm",

                    "--encoding", "UTF-8",
                    "--print-media-type",

                    "--disable-smart-shrinking",
                    "--enable-local-file-access",

                    "--javascript-delay", "500",

                    html_file,
                    pdf_file
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=60
            )

            # Check conversion error
            if result.returncode != 0:

                return JsonResponse(
                    {
                        "status": False,
                        "error": "HTML to PDF conversion failed",
                        "details": result.stderr.strip()
                    },
                    status=500
                )

            # Check generated PDF
            if not os.path.exists(pdf_file):

                return JsonResponse(
                    {
                        "status": False,
                        "error": "PDF file was not generated"
                    },
                    status=500
                )

            # Read PDF
            with open(pdf_file, "rb") as f:
                pdf_data = f.read()

            # PDF size
            size_mb = len(pdf_data) / (1024 * 1024)

            if size_mb > 5:

                return JsonResponse(
                    {
                        "status": False,
                        "error": "PDF size exceeds 5 MB",
                        "size_mb": round(size_mb, 2)
                    },
                    status=400
                )

        # Return PDF
        response = HttpResponse(
            pdf_data,
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            'inline; filename="output.pdf"'
        )

        return response

    except subprocess.TimeoutExpired:
        return JsonResponse(
            {
                "status": False,
                "error": "PDF conversion timeout"
            },
            status=500
        )

    except Exception as e:
        return JsonResponse(
            {
                "status": False,
                "error": "Internal server error",
                "details": str(e)
            },
            status=500
        )



import json
from io import BytesIO

from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION


@csrf_exempt
def json_to_word(request):

    if request.method != "POST":
        return JsonResponse({
            "status": "error",
            "message": "Only POST method is allowed"
        }, status=405)

    try:
        data = json.loads(request.body.decode("utf-8"))

        document = Document()

        # Page margins
        section = document.sections[0]
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

        # Default font
        styles = document.styles
        styles["Normal"].font.name = "Calibri"
        styles["Normal"].font.size = Pt(11)

        # Document title
        title = data.get("title", "Untitled Document")

        heading = document.add_heading(title, level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Document type
        document_type = data.get("documentType")

        if document_type:
            p = document.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(document_type)
            run.bold = True
            run.font.color.rgb = RGBColor(100, 100, 100)

        # Executive Summary
        executive_summary = data.get("executiveSummary")

        if executive_summary:
            document.add_heading("Executive Summary", level=1)
            document.add_paragraph(executive_summary)

        # Sections
        for section_data in data.get("sections", []):

            section_heading = section_data.get("heading")

            if section_heading:
                document.add_heading(section_heading, level=1)

            # Paragraphs
            for paragraph in section_data.get("paragraphs", []):
                document.add_paragraph(paragraph)

            # Bullet Points
            for bullet in section_data.get("bulletPoints", []):
                document.add_paragraph(
                    bullet,
                    style="List Bullet"
                )

        # Action Items
        action_items = data.get("actionItems", [])

        if action_items:
            document.add_heading("Action Items", level=1)

            for item in action_items:

                if isinstance(item, dict):
                    text = item.get("task", str(item))
                else:
                    text = str(item)

                document.add_paragraph(
                    text,
                    style="List Bullet"
                )

        # Conclusion
        conclusion = data.get("conclusion")

        if conclusion:
            document.add_heading("Conclusion", level=1)
            document.add_paragraph(conclusion)

        # Save document in memory
        buffer = BytesIO()
        document.save(buffer)
        buffer.seek(0)

        # Return downloadable Word file
        response = HttpResponse(
            buffer.getvalue(),
            content_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            )
        )

        response["Content-Disposition"] = (
            'attachment; filename="generated_document.docx"'
        )

        return response

    except json.JSONDecodeError:
        return JsonResponse({
            "status": "error",
            "message": "Invalid JSON"
        }, status=400)

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)
