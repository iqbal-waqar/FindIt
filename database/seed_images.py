"""Attach real photos to the demo items created by seed.sql.

    python database/seed_images.py                 # photos for demo items that have none
    python database/seed_images.py --force         # replace existing demo photos
    python database/seed_images.py --preview DIR   # only download into DIR, touch nothing
    python database/seed_images.py --from DIR      # upload reviewed files from DIR instead

Each demo item gets a Creative Commons photo found through Openverse (Flickr),
or failing that the lead photo of a Wikipedia article. The photo is compressed exactly like a
user upload (utils.image_utils) and stored through cloud.s3_service (S3 when
configured, local_uploads/ otherwise). Credits go to database/demo_image_credits.md.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests  # noqa: E402

from cloud import s3_service  # noqa: E402
from repositories.db_connection import cursor  # noqa: E402
from utils import image_utils  # noqa: E402

from PIL import ImageFile  # noqa: E402

ImageFile.LOAD_TRUNCATED_IMAGES = True

HERE = Path(__file__).resolve().parent
API = "https://en.wikipedia.org/w/api.php"
OPENVERSE = "https://api.openverse.org/v1/images/"
HEADERS = {"User-Agent": "FindIt-demo-seeder/1.0 (https://github.com/iqbal-waqar/FindIt)"}
GOOD_LICENSES = {"by", "by-sa", "cc0", "pdm"}
MIN_WIDTH = 600

QUERIES = {
    "Black leather wallet": ["black leather wallet", "leather wallet"],
    "Samsung phone with blue cover": ["samsung galaxy phone blue case", "samsung smartphone"],
    "Red steel flask bottle": ["red steel thermos flask", "stainless steel water bottle"],
    "Set of keys with red keychain": ["keys red keychain", "bunch of keys keyring"],
    "Brown shoulder bag": ["brown leather shoulder bag", "brown messenger bag"],
    "White earbuds case": ["white wireless earbuds case", "airpods case"],
    "National ID card": ["id card lanyard", "plastic card lanyard badge"],
    "White raglan sweatshirt": ["white raglan sweatshirt", "sweatshirt"],
}

ARTICLES = {
    "Black leather wallet": ["Wallet"],
    "Samsung phone with blue cover": ["Samsung Galaxy S23", "Samsung Galaxy A54", "Samsung Galaxy"],
    "Red steel flask bottle": ["Vacuum flask", "Water bottle"],
    "Set of keys with red keychain": ["Keychain", "Key (lock)"],
    "Brown shoulder bag": ["Messenger bag", "Satchel (bag)", "Handbag"],
    "White earbuds case": ["AirPods", "Earbuds"],
    "National ID card": ["Smart card", "Identity document"],
    "White raglan sweatshirt": ["Sweatshirt", "Hoodie"],
}


def _get(params):
    params = {"format": "json", "formatversion": 2, **params}
    response = requests.get(API, params=params, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return response.json()


def lead_photo(article):
    """Return (url, file_title, width) of the article's lead image, or None."""
    data = _get({"action": "query", "titles": article, "prop": "pageimages",
                 "piprop": "thumbnail|name", "pithumbsize": 1400, "redirects": 1})
    for page in data.get("query", {}).get("pages", []):
        thumb = page.get("thumbnail")
        name = page.get("pageimage")
        if not thumb or not name:
            continue
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        if thumb.get("width", 0) < MIN_WIDTH:
            continue
        return thumb["source"].split("?")[0], "File:" + name, thumb["width"]
    return None


def credit(file_title):
    data = _get({"action": "query", "titles": file_title, "prop": "imageinfo",
                 "iiprop": "extmetadata|url", "iiextmetadatafilter": "Artist|LicenseShortName"})
    for page in data.get("query", {}).get("pages", []):
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        artist = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "unknown")).strip()
        licence = meta.get("LicenseShortName", {}).get("value", "see file page")
        return artist, licence, info.get("descriptionurl", "")
    return "unknown", "see file page", ""


def openverse_photo(query):
    """Return (url, credit_text, page_url, width) for the first well-licensed Openverse result."""
    response = requests.get(OPENVERSE, params={"q": query, "page_size": 20, "mature": "false"},
                            headers=HEADERS, timeout=30)
    if response.status_code == 429:
        return None
    response.raise_for_status()
    for result in response.json().get("results", []):
        if result.get("license") not in GOOD_LICENSES:
            continue
        width = result.get("width") or 0
        if width and width < MIN_WIDTH:
            continue
        url = result.get("url", "")
        if not url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png")):
            continue
        licence = f"CC {result['license'].upper()} {result.get('license_version') or ''}".strip()
        credit_text = f"by {result.get('creator') or 'unknown'}, {licence}"
        return url, credit_text, result.get("foreign_landing_url", ""), width
    return None


def find_photo(title):
    """(url, source_label, credit_text, page_url) from Openverse, else a Wikipedia lead photo."""
    for query in QUERIES.get(title, []):
        found = openverse_photo(query)
        if found:
            url, credit_text, page, _ = found
            return url, f"Openverse '{query}'", credit_text, page
    for article in ARTICLES.get(title, []):
        found = lead_photo(article)
        if found:
            url, file_title, _ = found
            artist, licence, page = credit(file_title)
            return url, f"Wikipedia '{article}'", f"by {artist}, {licence}", page or file_title
    return None


def download(url, path):
    """Fetch the file, waiting and retrying when Wikimedia asks us to slow down."""
    import time
    for attempt in range(4):
        response = requests.get(url, headers=HEADERS, timeout=90)
        if response.status_code == 429 and attempt < 3:
            time.sleep(3 * (attempt + 1))
            continue
        response.raise_for_status()
        path.write_bytes(response.content)
        time.sleep(1)
        return path


def _slug(title):
    return re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")


def _option(flag):
    return Path(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else None


def store(item, path, credit_text, page, source, force):
    """Compress a photo, upload it and link it to the item. Returns a credits line or None."""
    if item["image_key"] and not force:
        print(f"- {item['title']}: already has a photo, skipping")
        return None
    data = image_utils.compress_for_upload(path)
    if item["image_key"]:
        s3_service.delete_image(item["image_key"])
    key = s3_service.upload_image(data)
    with cursor(commit=True) as cur:
        cur.execute("UPDATE items SET image_key = %s WHERE item_id = %s", (key, item["item_id"]))
    print(f"- {item['title']}: {source}, {len(data) // 1024} KB -> {key}")
    return f"- **{item['title']}**: {page}  \n  {credit_text}"


def main():
    force = "--force" in sys.argv
    preview, folder = _option("--preview"), _option("--from")

    if preview:
        preview.mkdir(parents=True, exist_ok=True)
        credits = {}
        for n, title in enumerate(QUERIES, 1):
            found = find_photo(title)
            if not found:
                print(f"- {title}: no photo found")
                continue
            url, source, credit_text, page = found
            target = preview / f"{n}_{_slug(title)}.jpg"
            download(url, target)
            credits[target.name] = {"source": source, "credit": credit_text, "page": page}
            print(f"- {title}: {source} -> {target.name}  ({credit_text})")
        (preview / "credits.json").write_text(json.dumps(credits, indent=1), encoding="utf-8")
        return

    with cursor() as cur:
        cur.execute("SELECT item_id, title, image_key FROM items WHERE finder_uid LIKE 'demo-%' ORDER BY item_id")
        items = cur.fetchall()
    if not items:
        print("No demo items found. Run:  python database/setup_db.py --seed")
        return

    credits = ["# Demo item photos", "", "Creative Commons photos found through Openverse (Flickr) "
               "or Wikipedia article lead images (Wikimedia Commons).", ""]

    if folder:
        meta_path = folder / "credits.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        for item in items:
            matches = [p for p in folder.glob("*.jpg") if p.stem.split("_", 1)[-1] == _slug(item["title"])]
            if not matches:
                print(f"- {item['title']}: no file named *_{_slug(item['title'])}.jpg in {folder}")
                continue
            info = meta.get(matches[0].name, {})
            line = store(item, matches[0], info.get("credit", "see source"), info.get("page", ""),
                         info.get("source", f"file {matches[0].name}"), force)
            if line:
                credits.append(line)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            for item in items:
                if item["image_key"] and not force:
                    print(f"- {item['title']}: already has a photo, skipping")
                    continue
                found = find_photo(item["title"])
                if not found:
                    print(f"- {item['title']}: no photo found, skipping")
                    continue
                url, source, credit_text, page = found
                line = store(item, download(url, Path(tmp) / "photo"), credit_text, page, source, force)
                if line:
                    credits.append(line)

    (HERE / "demo_image_credits.md").write_text("\n".join(credits) + "\n", encoding="utf-8")
    print(f"Done. Storage: {s3_service.storage_mode()}. Credits: database/demo_image_credits.md")


if __name__ == "__main__":
    main()
