"""Loads configuration from the .env file. No secrets live in the code."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DATA_DIR = Path.home() / ".findit"
CACHE_DIR = APP_DATA_DIR / "cache"
LOCAL_UPLOAD_DIR = BASE_DIR / "local_uploads"
LOG_DIR = BASE_DIR / "logs"


def _load_env_file():
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    try:
        from dotenv import load_dotenv
        load_dotenv(env_path)
        return
    except ImportError:
        pass
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _get(name, default=""):
    return (os.environ.get(name) or default).strip()


def _find_ca_bundle():
    """Path of the operating system's CA certificates, used to verify TLS connections."""
    for candidate in (
        "/etc/ssl/certs/ca-certificates.crt",
        "/etc/pki/tls/certs/ca-bundle.crt",
        "/etc/ssl/cert.pem",
    ):
        if os.path.exists(candidate):
            return candidate
    try:
        import certifi
        return certifi.where()
    except ImportError:
        return ""


class Settings:
    def __init__(self):
        _load_env_file()
        self.db_host = _get("DB_HOST", "localhost")
        self.db_port = int(_get("DB_PORT", "3306") or 3306)
        self.db_user = _get("DB_USER", "root")
        self.db_password = _get("DB_PASSWORD")
        self.db_name = _get("DB_NAME", "findit")
        ssl_default = "true" if self.db_host.endswith("tidbcloud.com") else "false"
        self.db_ssl = _get("DB_SSL", ssl_default).lower() in ("1", "true", "yes")
        self.db_ssl_ca = _get("DB_SSL_CA") or _find_ca_bundle()
        self.aws_access_key_id = _get("AWS_ACCESS_KEY_ID")
        self.aws_secret_access_key = _get("AWS_SECRET_ACCESS_KEY")
        self.aws_region = _get("AWS_REGION")
        self.s3_bucket = _get("S3_BUCKET_NAME")
        self.firebase_api_key = _get("FIREBASE_WEB_API_KEY")
        oauth_path = _get("GOOGLE_OAUTH_CLIENT_PATH", "credentials/google_oauth_client.json")
        self.google_oauth_client_path = (
            Path(oauth_path) if os.path.isabs(oauth_path) else BASE_DIR / oauth_path
        )
        self.allowed_email_domain = _get("ALLOWED_EMAIL_DOMAIN").lower().lstrip("@")
        self.city_name = _get("CITY_NAME")
        self.auth_dev_mode = _get("AUTH_DEV_MODE", "false").lower() in ("1", "true", "yes")

        for folder in (APP_DATA_DIR, CACHE_DIR, LOG_DIR):
            folder.mkdir(parents=True, exist_ok=True)

    @property
    def s3_configured(self):
        return bool(self.aws_access_key_id and self.aws_secret_access_key
                    and self.aws_region and self.s3_bucket)

    @property
    def google_login_configured(self):
        return bool(self.firebase_api_key) and self.google_oauth_client_path.exists()


settings = Settings()
