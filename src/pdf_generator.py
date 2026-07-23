from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth


# Coordinates use PDF points measured from the bottom-left corner.
# Your PDF pages are 960 x 720 points.
PAGE_WIDTH = 960
PAGE_HEIGHT = 720

# Initial positions based on the blank name areas in your PDF.
PAGE_SETTINGS = {
    0: {
        "x": PAGE_WIDTH / 2,
        "y": 405,
        "font": "Times-Roman",
        "font_size": 38,
        "minimum_font_size": 10,
        "maximum_width": 420,
        "underline": True,
    },
    1: {
        "x": PAGE_WIDTH / 2,
        "y": 480,
        "font": "Times-Roman",
        "font_size": 38,
        "minimum_font_size": 10,
        "maximum_width": 400,
        "underline": True,
    },
}


def calculate_font_size(
    text: str,
    font_name: str,
    preferred_size: float,
    minimum_size: float,
    maximum_width: float,
) -> float:
    """
    Reduce the font size only when the recipient name is too wide.
    """
    font_size = preferred_size

    while (
        font_size > minimum_size
        and stringWidth(text, font_name, font_size) > maximum_width
    ):
        font_size -= 0.5

    return font_size


def create_name_overlay(
    recipient_name: str,
    page_width: float,
    page_height: float,
    settings: dict,
) -> PdfReader:
    """
    Create a transparent one-page PDF containing only the recipient name.
    """
    memory_file = BytesIO()

    pdf_canvas = canvas.Canvas(
        memory_file,
        pagesize=(page_width, page_height),
    )

    font_name = settings["font"]

    font_size = calculate_font_size(
        text=recipient_name,
        font_name=font_name,
        preferred_size=settings["font_size"],
        minimum_size=settings["minimum_font_size"],
        maximum_width=settings["maximum_width"],
    )

    x = settings["x"]
    y = settings["y"]

    pdf_canvas.setFont(font_name, font_size)
    pdf_canvas.drawCentredString(x, y, recipient_name)

    if settings.get("underline", False):
        text_width = stringWidth(
            recipient_name,
            font_name,
            font_size,
        )

        underline_y = y - 2
        underline_left = x - (text_width / 2)
        underline_right = x + (text_width / 2)

        pdf_canvas.setLineWidth(0.6)
        pdf_canvas.line(
            underline_left,
            underline_y,
            underline_right,
            underline_y,
        )

    pdf_canvas.save()
    memory_file.seek(0)

    return PdfReader(memory_file)


def create_personalized_pdf(
    template_file: Path,
    output_file: Path,
    recipient_name: str,
) -> Path:
    """
    Place one recipient name on both pages of the certificate PDF.

    The original PDF template is never modified.
    """
    if not template_file.exists():
        raise FileNotFoundError(
            f"PDF template not found: {template_file}"
        )

    template_reader = PdfReader(str(template_file))

    if len(template_reader.pages) != 2:
        raise ValueError(
            "The certificate template must contain exactly two pages. "
            f"Found: {len(template_reader.pages)}"
        )

    writer = PdfWriter()

    for page_index, template_page in enumerate(template_reader.pages):
        settings = PAGE_SETTINGS.get(page_index)

        if settings is None:
            raise ValueError(
                f"No recipient-name settings exist for page "
                f"{page_index + 1}."
            )

        page_width = float(template_page.mediabox.width)
        page_height = float(template_page.mediabox.height)

        overlay_reader = create_name_overlay(
            recipient_name=recipient_name,
            page_width=page_width,
            page_height=page_height,
            settings=settings,
        )

        overlay_page = overlay_reader.pages[0]
        template_page.merge_page(overlay_page)

        writer.add_page(template_page)

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("wb") as file_handle:
        writer.write(file_handle)

    return output_file