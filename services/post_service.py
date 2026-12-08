"""Posting and removing found items."""
from cloud import s3_service
from config.constants import (CATEGORIES, EVENT_POSTED, LOCATIONS, STATUS_AVAILABLE)
from models import Item
from repositories import item_repository
from services import history_service, index_service, match_service
from utils import image_utils
from utils.logger import get_logger
from utils.validators import (ValidationError, optional, parse_date, require,
                              validate_image_path)

log = get_logger("posts")


def create_found_item(user, title, category, location, location_detail, date_text,
                      description, contact, image_path=None):
    """Validate -> photo to S3 -> row in MySQL -> history -> hash index -> match queue."""
    title = require(title, "Title", 120)
    if category not in CATEGORIES:
        raise ValidationError("Please choose a category.")
    if location not in LOCATIONS:
        raise ValidationError("Please choose where you found it.")
    location_detail = optional(location_detail, "Exact spot", 160)
    date_found = parse_date(date_text, "Date found")
    description = optional(description, "Description", 2000)
    contact = require(contact, "Contact", 190)

    image_key = ""
    if image_path:
        validate_image_path(image_path)
        try:
            data = image_utils.compress_for_upload(image_path)
        except Exception:
            raise ValidationError("That file could not be read as an image.")
        image_key = s3_service.upload_image(data)

    item = Item(
        item_id=None, finder_uid=user.uid, title=title, category=category,
        location_found=location, location_detail=location_detail, date_found=date_found,
        contact_info=contact, description=description, image_key=image_key,
        status=STATUS_AVAILABLE,
    )
    item_id = item_repository.create(item)
    history_service.record(
        item_id, EVENT_POSTED, f"Posted by {user.name} - found at {item.full_location}"
    )
    saved = item_repository.get_by_id(item_id)
    index_service.index.add(saved)

    match_service.enqueue_item(item_id)
    match_service.process_queue()
    log.info("Item %s posted by %s", item_id, user.email)
    return saved


def delete_item(user, item):
    if item.finder_uid != user.uid:
        raise ValidationError("Only the person who posted this item can delete it.")
    item_repository.delete(item.item_id)
    index_service.index.remove(item.item_id)
    s3_service.delete_image(item.image_key)


def my_posts(user):
    return item_repository.list_by_finder(user.uid)


def get_item(item_id):
    """Fresh copy from MySQL; also refreshes the cached copy in the index."""
    item = item_repository.get_by_id(item_id)
    if item is not None:
        index_service.index.add(item)
    else:
        index_service.index.remove(item_id)
    return item
