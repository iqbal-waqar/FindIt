"""Lost-alert matching, driven by a queue.

Every new found item and every new lost alert is enqueued as a MatchRequest.
process_queue() dequeues them in arrival order (FIFO), finds candidates through
the hash-table index, scores them and stores matches above the threshold.
"""
import threading
from dataclasses import dataclass

from config.constants import MATCH_THRESHOLD, STATUS_AVAILABLE
from data_structures import Queue
from repositories import item_repository, lost_alert_repository
from services import index_service
from utils.logger import get_logger
from utils.scoring import match_score
from utils.text_utils import tokenize

log = get_logger("matcher")


@dataclass
class MatchRequest:
    kind: str        # "item" (new found item) or "alert" (new lost alert)
    ref_id: int


_queue = Queue()
_lock = threading.Lock()


def enqueue_item(item_id):
    with _lock:
        _queue.enqueue(MatchRequest("item", item_id))


def enqueue_alert(alert_id):
    with _lock:
        _queue.enqueue(MatchRequest("alert", alert_id))


def queue_size():
    return len(_queue)


def _match_new_item(item_id):
    item = index_service.index.get_item(item_id) or item_repository.get_by_id(item_id)
    if item is None or item.status != STATUS_AVAILABLE:
        return 0
    created = 0
    for alert in lost_alert_repository.list_active():
        if alert.user_uid == item.finder_uid:
            continue
        score, _ = match_score(alert, item)
        if score >= MATCH_THRESHOLD and lost_alert_repository.add_match(alert.alert_id, item.item_id, score):
            created += 1
    return created


def _match_new_alert(alert_id):
    alert = lost_alert_repository.get_by_id(alert_id)
    if alert is None or alert.status != "active":
        return 0
    index_service.ensure_loaded()
    candidates = index_service.index.candidates(
        alert.category, alert.location_lost, tokenize(alert.search_text)
    )
    created = 0
    for item in candidates:
        if item.status != STATUS_AVAILABLE or item.finder_uid == alert.user_uid:
            continue
        score, _ = match_score(alert, item)
        if score >= MATCH_THRESHOLD and lost_alert_repository.add_match(alert.alert_id, item.item_id, score):
            created += 1
    return created


def process_queue():
    """Handle every waiting request. Returns the number of new matches."""
    total = 0
    while True:
        with _lock:
            if _queue.is_empty():
                break
            request = _queue.dequeue()
        try:
            if request.kind == "item":
                total += _match_new_item(request.ref_id)
            else:
                total += _match_new_alert(request.ref_id)
        except Exception as error:
            log.warning("Match request %s failed: %s", request, error)
    if total:
        log.info("Matcher created %d new match(es)", total)
    return total
