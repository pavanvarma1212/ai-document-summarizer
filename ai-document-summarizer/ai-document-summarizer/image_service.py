"""Image normalization helpers for document OCR."""

from dataclasses import dataclass
from io import BytesIO
from typing import Protocol

from PIL import Image, ImageOps


class UploadedImage(Protocol):
    name: str

    def getvalue(self) -> bytes: ...


@dataclass(frozen=True)
class PreparedImage:
    name: str
    data: bytes
    type: str = "image/jpeg"

    def getvalue(self) -> bytes:
        return self.data


def prepare_image(image_file: UploadedImage) -> PreparedImage:
    """Apply EXIF orientation and normalize an uploaded image to JPEG."""
    with Image.open(BytesIO(image_file.getvalue())) as source:
        image = ImageOps.exif_transpose(source)
        if image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        ):
            rgba_image = image.convert("RGBA")
            background = Image.new("RGB", rgba_image.size, "white")
            background.paste(rgba_image, mask=rgba_image.getchannel("A"))
            image = background
        else:
            image = image.convert("RGB")

        output = BytesIO()
        image.save(output, format="JPEG", quality=95, optimize=True)

    return PreparedImage(
        name=f"{image_file.name.rsplit('.', 1)[0]}.jpg",
        data=output.getvalue(),
    )
