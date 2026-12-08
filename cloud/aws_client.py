"""Creates boto3 clients from the keys in .env."""
import threading

from config.settings import settings

_s3_client = None
_lock = threading.Lock()


def get_s3_client():
    global _s3_client
    if _s3_client is None:
        with _lock:
            if _s3_client is None:
                import boto3
                _s3_client = boto3.client(
                    "s3",
                    region_name=settings.aws_region,
                    aws_access_key_id=settings.aws_access_key_id,
                    aws_secret_access_key=settings.aws_secret_access_key,
                )
    return _s3_client
