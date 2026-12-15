import io
import os

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def to_webp(fp, max_side: int, quality: int = 82) -> ContentFile:
    """Return the image as a WebP ContentFile no larger than max_side on either edge."""
    fp.seek(0)
    img = ImageOps.exif_transpose(Image.open(fp))
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=quality)
    return ContentFile(out.getvalue())


def webp_name(original: str, suffix: str = "") -> str:
    base = os.path.splitext(os.path.basename(original))[0]
    return f"{base}{suffix}.webp"
