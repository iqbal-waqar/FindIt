"""Item photo storage.

With AWS keys in .env, photos live in a private S3 bucket and the app reads them
with its own credentials (the bucket does not need public access).
Without AWS keys, photos are saved in local_uploads/ so the app still works on
one computer while you develop.
"""
import uuid

from cloud.aws_client import get_s3_client
from config.settings import CACHE_DIR, LOCAL_UPLOAD_DIR, settings
from utils.logger import get_logger

log = get_logger("storage")
S3_PREFIX = "items/"
LOCAL_PREFIX = "local/"


def storage_mode():
    return "AWS S3" if settings.s3_configured else "Local folder"


def upload_image(data):
    """Store JPEG bytes and return the key saved in items.image_key."""
    name = f"{uuid.uuid4().hex}.jpg"
    if settings.s3_configured:
        key = S3_PREFIX + name
        get_s3_client().put_object(
            Bucket=settings.s3_bucket, Key=key, Body=data, ContentType="image/jpeg"
        )
        log.info("Uploaded %s to S3 bucket %s", key, settings.s3_bucket)
        return key
    LOCAL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (LOCAL_UPLOAD_DIR / name).write_bytes(data)
    return LOCAL_PREFIX + name


def _cache_path(key):
    return CACHE_DIR / key.replace("/", "_")


def fetch_image(key):
    """Return the image bytes for a key, or None if it cannot be loaded."""
    if not key:
        return None
    if key.startswith(LOCAL_PREFIX):
        path = LOCAL_UPLOAD_DIR / key[len(LOCAL_PREFIX):]
        return path.read_bytes() if path.exists() else None

    cached = _cache_path(key)
    if cached.exists():
        return cached.read_bytes()
    if not settings.s3_configured:
        return None
    try:
        response = get_s3_client().get_object(Bucket=settings.s3_bucket, Key=key)
        data = response["Body"].read()
    except Exception as error:          # network / permissions / missing object
        log.warning("Could not download %s: %s", key, error)
        return None
    cached.write_bytes(data)
    return data


def delete_image(key):
    if not key:
        return
    try:
        if key.startswith(LOCAL_PREFIX):
            (LOCAL_UPLOAD_DIR / key[len(LOCAL_PREFIX):]).unlink(missing_ok=True)
        elif settings.s3_configured:
            get_s3_client().delete_object(Bucket=settings.s3_bucket, Key=key)
        _cache_path(key).unlink(missing_ok=True)
    except Exception as error:
        log.warning("Could not delete %s: %s", key, error)
