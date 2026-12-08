"""Optional rule: only email addresses of one domain may sign in (e.g. a company or city portal)."""
from config.settings import settings


class DomainNotAllowed(Exception):
    pass


def check(email):
    domain = settings.allowed_email_domain
    if domain and not (email or "").lower().endswith("@" + domain):
        raise DomainNotAllowed(f"Please sign in with your @{domain} account.")
