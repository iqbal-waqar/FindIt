"""Base class for screens and the error-handling decorator for event handlers."""
import functools

from utils.logger import get_logger
from utils.validators import ValidationError

log = get_logger("ui")


def friendly_error(error):
    """Turn an exception into a message that is safe to show in the UI."""
    from auth.domain_guard import DomainNotAllowed
    from auth.firebase_auth import FirebaseAuthError

    if isinstance(error, (ValidationError, DomainNotAllowed, FirebaseAuthError)):
        return str(error)
    name = type(error).__name__
    text = str(error)
    if "mysql" in type(error).__module__.lower() or name in ("PoolError", "InterfaceError"):
        return "Could not reach the database. Check your connection and try again."
    if name in ("ConnectionError", "Timeout", "ConnectTimeout", "ReadTimeout"):
        return "Network problem. Check your internet connection and try again."
    return f"Something went wrong: {text or name}"


def safe(handler):
    """Wrap an async screen method so errors show as a message instead of crashing."""
    @functools.wraps(handler)
    async def wrapper(self, *args):
        try:
            await handler(self, *args)
        except Exception as error:
            if not isinstance(error, ValidationError):
                log.exception("Error in %s", handler.__name__)
            self.app.toast(friendly_error(error), "error")
    return wrapper


class Screen:
    nav_key = ""            # which sidebar entry is highlighted

    def __init__(self, app):
        self.app = app
        self.page = app.page
        self.user = app.user

    def build(self):
        raise NotImplementedError

    async def load(self):
        """Fetch data after the screen is shown (runs in the background)."""
