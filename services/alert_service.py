"""Lost alerts: "I lost my ..." posts that get matched with found items."""
from config.constants import CATEGORIES, LOCATIONS
from models import LostAlert
from repositories import lost_alert_repository
from services import match_service
from utils.validators import ValidationError, optional, require


def create_alert(user, title, category, location, description):
    title = require(title, "What did you lose", 120)
    if category not in CATEGORIES:
        raise ValidationError("Please choose a category.")
    if location and location not in LOCATIONS:
        raise ValidationError("Please choose a valid place.")
    description = optional(description, "Description", 2000)
    alert = LostAlert(None, user.uid, title, category, location or "", description)
    alert.alert_id = lost_alert_repository.create(alert)

    match_service.enqueue_alert(alert.alert_id)
    new_matches = match_service.process_queue()
    return alert, new_matches


def my_alerts_with_matches(user):
    """Returns [(alert, [AlertMatch, ...]), ...] and marks the matches as seen."""
    alerts = lost_alert_repository.list_by_user(user.uid)
    matches = lost_alert_repository.list_matches_for_user(user.uid)
    by_alert = {}
    for match in matches:
        by_alert.setdefault(match.alert_id, []).append(match)
    lost_alert_repository.mark_seen(user.uid)
    return [(alert, by_alert.get(alert.alert_id, [])) for alert in alerts]


def unseen_count(user):
    return lost_alert_repository.count_unseen(user.uid)


def close_alert(user, alert):
    if alert.user_uid != user.uid:
        raise ValidationError("You can only close your own alerts.")
    lost_alert_repository.close(alert.alert_id)
