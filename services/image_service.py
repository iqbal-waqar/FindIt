"""Loads item photos for display, with small cached thumbnails for the feed."""
from cloud import s3_service
from config.settings import CACHE_DIR
from utils import image_utils
from utils.logger import get_logger

log = get_logger("images")
_memory = {}            # (key, max_side) -> bytes
_MEMORY_LIMIT = 200


def get_image(key, max_side=640):
    """Return JPEG bytes no larger than max_side, or None when there is no photo."""
    if not key:
        return None
    cache_key = (key, max_side)
    if cache_key in _memory:
        return _memory[cache_key]

    thumb_file = CACHE_DIR / f"{key.replace('/', '_')}.{max_side}.jpg"
    if thumb_file.exists():
        data = thumb_file.read_bytes()
    else:
        original = s3_service.fetch_image(key)
        if original is None:
            return None
        try:
            data = image_utils.make_thumbnail(original, max_side)
        except Exception as error:
            log.warning("Could not resize %s: %s", key, error)
            return None
        try:
            thumb_file.write_bytes(data)
        except OSError:
            pass

    if len(_memory) >= _MEMORY_LIMIT:
        _memory.pop(next(iter(_memory)))
    _memory[cache_key] = data
    return data
