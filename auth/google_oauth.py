"""Step 1 of login: open the browser, let the user pick a Google account,
and receive a Google ID token back on a temporary localhost port."""
from config.settings import settings

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
]

_SUCCESS_PAGE = "You are signed in to FindIt. You can close this tab and return to the app."


def get_google_id_token():
    """Blocks until the browser login finishes. Returns the Google ID token."""
    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(
        str(settings.google_oauth_client_path), scopes=SCOPES
    )
    credentials = flow.run_local_server(
        port=0,
        prompt="select_account",
        authorization_prompt_message="",
        success_message=_SUCCESS_PAGE,
        timeout_seconds=180,
    )
    if not credentials.id_token:
        raise RuntimeError("Google did not return an ID token. Please try again.")
    return credentials.id_token
