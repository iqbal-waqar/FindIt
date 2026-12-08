"""Sign-in, sign-out and the current user."""
import hashlib

from auth import domain_guard, firebase_auth, google_oauth, session_manager
from config.settings import settings
from repositories import user_repository
from utils.logger import get_logger
from utils.validators import ValidationError, require, validate_email

log = get_logger("auth")
_current_user = None


def current_user():
    return _current_user


def _set_user(user):
    global _current_user
    _current_user = user
    return user


def _store_user(uid, name, email, photo_url=""):
    user = user_repository.upsert_on_login(uid, name, email, photo_url)
    if user is None:
        raise ValidationError(
            "This email is already registered with a different sign-in method."
        )
    return user


def login_with_google():
    """Browser Google login -> Firebase user -> row in MySQL. Blocking."""
    if not settings.google_login_configured:
        raise ValidationError(
            "Google sign-in is not configured yet. Add FIREBASE_WEB_API_KEY and the "
            "OAuth client file (see docs/firebase_setup.md)."
        )
    google_token = google_oauth.get_google_id_token()
    account = firebase_auth.sign_in_with_google_token(google_token)
    domain_guard.check(account["email"])
    user = _store_user(account["uid"], account["name"], account["email"], account["photo_url"])
    session_manager.save(user.uid, account["refresh_token"])
    log.info("Signed in %s", user.email)
    return _set_user(user)


def login_dev(name, email):
    """Developer sign-in without Google. Only when AUTH_DEV_MODE=true."""
    if not settings.auth_dev_mode:
        raise ValidationError("Developer sign-in is turned off.")
    name = require(name, "Name", 120)
    email = validate_email(email)
    uid = "dev-" + hashlib.sha1(email.encode("utf-8")).hexdigest()[:20]
    user = _store_user(uid, name, email)
    session_manager.save(user.uid, dev=True)
    return _set_user(user)


def restore_session():
    """Called at startup. Returns the saved user or None."""
    saved = session_manager.load()
    if not saved or not saved.get("uid"):
        return None
    uid = saved["uid"]
    if saved.get("dev"):
        if not settings.auth_dev_mode:
            session_manager.clear()
            return None
    else:
        if not settings.firebase_api_key or not saved.get("refresh_token"):
            return None
        try:
            if firebase_auth.refresh_session(saved["refresh_token"]) != uid:
                session_manager.clear()
                return None
        except Exception as error:      # offline: keep the file, ask to sign in again
            log.warning("Could not verify saved session: %s", error)
            return None
    user = user_repository.get_by_uid(uid)
    return _set_user(user) if user else None


def logout():
    session_manager.clear()
    _set_user(None)


def update_phone(phone):
    phone = (phone or "").strip()
    if len(phone) > 30:
        raise ValidationError("Phone number is too long.")
    user_repository.update_phone(_current_user.uid, phone)
    _current_user.phone = phone
    return _current_user
