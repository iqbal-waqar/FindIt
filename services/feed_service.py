"""The feed: latest found items, filtered through the hash-table index."""
from services import index_service


def refresh():
    """Reload from MySQL (other users' new posts) and rebuild the index."""
    return index_service.refresh_from_db()


def search(query="", category="", location="", only_available=True):
    index_service.ensure_loaded()
    return index_service.index.search(query, category, location, only_available)
