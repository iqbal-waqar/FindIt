"""Image helpers (Pillow). Photos are shrunk before upload to keep S3 usage tiny."""
import io

from PIL import Image, ImageOps

UPLOAD_MAX_SIDE = 1600
UPLOAD_QUALITY = 85


def _to_jpeg_bytes(image, quality):
    if image.mode not in ("RGB", "L"):
        background = Image.new("RGB", image.size, (255, 255, 255))
        rgba = image.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        image = background
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality, optimize=True)
    return buffer.getvalue()


def compress_for_upload(path):
    """Read a photo from disk and return compressed JPEG bytes."""
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)      # respect phone rotation
        image.thumbnail((UPLOAD_MAX_SIDE, UPLOAD_MAX_SIDE))
        return _to_jpeg_bytes(image, UPLOAD_QUALITY)


def make_thumbnail(data, max_side=640):
    """Shrink image bytes for fast display in the feed."""
    with Image.open(io.BytesIO(data)) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((max_side, max_side))
        return _to_jpeg_bytes(image, 82)
