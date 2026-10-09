"""Export helpers for document summaries and extracted text."""

from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont


PAGE_WIDTH = 1200
PAGE_HEIGHT = 1600
MARGIN = 80
LINE_SPACING = 12


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_candidates = [
        Path("C:/Windows/Fonts/Nirmala.ttc"),
        Path(
            "/usr/share/fonts/truetype/noto/"
            "NotoSansDevanagari-Regular.ttf"
        ),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
    ]
    for font_path in font_candidates:
        if font_path.is_file():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def _wrapped_lines(summary: str, font: ImageFont.ImageFont) -> list[str]:
    probe = Image.new("RGB", (1, 1))
    draw = ImageDraw.Draw(probe)
    lines: list[str] = []
    max_width = PAGE_WIDTH - (2 * MARGIN)

    for paragraph in summary.splitlines() or [""]:
        if not paragraph:
            lines.append("")
            continue

        words = paragraph.split()
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if line and draw.textlength(candidate, font=font) > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
            while draw.textlength(line, font=font) > max_width:
                split_at = max(1, len(line) - 1)
                while split_at > 1 and draw.textlength(
                    line[:split_at], font=font
                ) > max_width:
                    split_at -= 1
                lines.append(line[:split_at])
                line = line[split_at:]
        if line:
            lines.append(line)

    return lines or [""]


def _render_summary_pages(summary: str) -> list[Image.Image]:
    title_font = _font(42)
    body_font = _font(28)
    lines = _wrapped_lines(summary, body_font)
    title_height = 72
    line_height = body_font.size + LINE_SPACING
    lines_per_page = max(
        1,
        (PAGE_HEIGHT - (2 * MARGIN) - title_height) // line_height,
    )
    pages: list[Image.Image] = []

    page_slices = [
        lines[index:index + lines_per_page]
        for index in range(0, len(lines), lines_per_page)
    ]
    for page_lines in page_slices:
        page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
        _draw_summary_page(
            page,
            page_lines,
            title_font,
            body_font,
            title_height,
            line_height,
        )
        pages.append(page)

    return pages


def _draw_summary_page(
    page: Image.Image,
    lines: list[str],
    title_font: ImageFont.ImageFont,
    body_font: ImageFont.ImageFont,
    title_height: int,
    line_height: int,
) -> None:
    draw = ImageDraw.Draw(page)
    draw.text(
        (MARGIN, MARGIN),
        "AI Document Summary",
        fill="#172554",
        font=title_font,
    )
    y = MARGIN + title_height
    for line in lines:
        draw.text((MARGIN, y), line, fill="#111827", font=body_font)
        y += line_height


def create_summary_image(summary: str, image_format: str) -> bytes:
    """Render a summary as a PNG or JPEG image."""
    normalized_format = image_format.upper()
    if normalized_format not in {"PNG", "JPEG"}:
        raise ValueError("Image format must be PNG or JPEG.")

    title_font = _font(42)
    body_font = _font(28)
    lines = _wrapped_lines(summary, body_font)
    title_height = 72
    line_height = body_font.size + LINE_SPACING
    image_height = max(
        550,
        (2 * MARGIN) + title_height + len(lines) * line_height,
    )
    image = Image.new("RGB", (PAGE_WIDTH, image_height), "white")
    _draw_summary_page(
        image,
        lines,
        title_font,
        body_font,
        title_height,
        line_height,
    )
    output = BytesIO()
    if normalized_format == "PNG":
        image.save(output, format="PNG", optimize=True)
    else:
        image.save(output, format="JPEG", quality=92, optimize=True)
    return output.getvalue()


def create_summary_pdf(summary: str) -> bytes:
    """Render a summary as a multipage PDF."""
    pages = _render_summary_pages(summary)
    output = BytesIO()
    pages[0].save(
        output,
        format="PDF",
        save_all=True,
        append_images=pages[1:],
        resolution=150.0,
    )
    return output.getvalue()

def create_export_bundle(summary: str, extracted_text: str) -> bytes:
    """Build a ZIP containing the summary and its extracted source text."""
    output = BytesIO()
    with ZipFile(output, mode="w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("summary.txt", summary)
        archive.writestr("extracted_text.txt", extracted_text)
    return output.getvalue()
