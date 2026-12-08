"""Step 2 of login: exchange the Google ID token for a Firebase user
(Firebase Authentication REST API)."""
import requests

from config.settings import settings

_IDP_URL = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp"
_TOKEN_URL = "https://securetoken.googleapis.com/v1/token"
_TIMEOUT = 20


class FirebaseAuthError(Exception):
    pass


def _error_message(response):
    try:
        return response.json()["error"]["message"]
    except Exception:
        return f"HTTP {response.status_code}"


def sign_in_with_google_token(google_id_token):
    """Returns {"uid", "email", "name", "photo_url", "refresh_token"}."""
    response = requests.post(
        _IDP_URL,
        params={"key": settings.firebase_api_key},
        json={
            "postBody": f"id_token={google_id_token}&providerId=google.com",
            "requestUri": "http://localhost",
            "returnIdpCredential": True,
            "returnSecureToken": True,
        },
        timeout=_TIMEOUT,
    )
    if response.status_code != 200:
        raise FirebaseAuthError(f"Firebase sign-in failed: {_error_message(response)}")
    data = response.json()
    email = data.get("email", "")
    return {
        "uid": data["localId"],
        "email": email,
        "name": data.get("displayName") or data.get("fullName") or email.split("@")[0],
        "photo_url": data.get("photoUrl", ""),
        "refresh_token": data.get("refreshToken", ""),
    }


def refresh_session(refresh_token):
    """Checks a saved session with Firebase. Returns the uid, or None if expired."""
    response = requests.post(
        _TOKEN_URL,
        params={"key": settings.firebase_api_key},
        data={"grant_type": "refresh_token", "refresh_token": refresh_token},
        timeout=_TIMEOUT,
    )
    if response.status_code != 200:
        return None
    return response.json().get("user_id")
