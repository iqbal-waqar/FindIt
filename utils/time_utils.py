from datetime import date, datetime


def time_ago(moment, now=None):
    """datetime -> "just now", "5 min ago", "3 h ago", "2 days ago", "12 Nov 2026"."""
    if moment is None:
        return ""
    now = now or datetime.now()
    seconds = int((now - moment).total_seconds())
    if seconds < 60:
        return "just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} h ago"
    days = hours // 24
    if days == 1:
        return "yesterday"
    if days < 7:
        return f"{days} days ago"
    return moment.strftime("%d %b %Y")


def format_date(value):
    if isinstance(value, (date, datetime)):
        return value.strftime("%d %b %Y")
    return str(value or "")


def format_datetime(value):
    if isinstance(value, datetime):
        return value.strftime("%d %b %Y, %I:%M %p")
    return str(value or "")
