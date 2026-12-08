<p align="center">
  <img src="assets/logo/findit-wordmark-white.png" alt="FindIt - Smart Lost & Found" width="520">
</p>

# FindIt - Smart Lost & Found System

A desktop app for a whole city. Users report lost or found items. The system
matches the reports using categories, locations and keywords.

Whoever finds an item posts a photo, the kind of place it was found (railway
station, mall, park, bus...), the exact spot and how to contact them. Whoever
lost something searches the feed or creates a lost alert, and FindIt suggests
matching found items automatically. The owner sends a "This is mine!" claim with
proof; the finder reviews claims in the order they arrive and hands the item over.

| Requirement | Where it is used |
|---|---|
| **Hash table** (`data_structures/hash_table.py`) | Search index: keyword / category / place -> item ids (`services/index_service.py`) |
| **Queue** (`data_structures/linked_queue.py`) | Claim requests per item, first come first served (`services/claim_service.py`), and match requests for lost alerts (`services/match_service.py`) |
| **Linked list** (`data_structures/linked_list.py`) | Item history timeline (`services/history_service.py`, `ui/components/timeline.py`) |
| **MySQL** | All data (`database/schema.sql`, `repositories/`) - local MySQL or AWS RDS |
| **Cloud** | AWS S3 for photos (`cloud/s3_service.py`), Firebase Authentication for Google sign-in (`auth/`) |
| **UI** | Flet 1.x, light theme (`ui/`) |

## 1. Install

Python 3.10 or newer.

```bash
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Linux only: the photo chooser needs `zenity` (`sudo apt install zenity`). If the
window does not open, install the Flet Linux prerequisites listed at
https://flet.dev/docs/getting-started/installation

## 2. Configure

```bash
cp .env.example .env
```

Fill in `.env`:

1. **MySQL** - `DB_HOST`, `DB_USER`, `DB_PASSWORD` (local MySQL, or the RDS endpoint). Required.
2. **City** - `CITY_NAME`, shown in the window title and on the login screen.
3. **AWS S3** - see `docs/aws_setup.md`. Leave empty to keep photos in `local_uploads/` while developing.
4. **Firebase** - see `docs/firebase_setup.md`. Until that is done, keep `AUTH_DEV_MODE=true`
   and use the developer sign-in form on the login screen.

## 3. Create the database

```bash
python database/setup_db.py --seed     # --seed adds 8 demo items
```

## 4. Run

```bash
python main.py
```

## 5. Tests

```bash
python -m pytest -q
```

The tests cover the three data structures and the full flow
(post -> search -> claim queue -> history -> lost-alert matching) against an
in-memory fake database, so they need no MySQL or AWS.

## How a report flows through the app

1. Finder fills the form -> photo is compressed and uploaded to **S3**.
2. The item row is saved in **MySQL**; a "Posted" node starts its **linked list** history.
3. Its keywords, category and place are inserted into the **hash table** index.
4. A match request is put in the **queue**; the matcher dequeues it and compares the
   item with active lost alerts (score = category 40 + place 30 + keywords 30).
5. Owners send claims; the finder reviews them from the claim **queue**, oldest first.
6. Accept -> hand over -> "Mark as returned". Every step is appended to the history list.

## Locations

Because a city has far too many places for a dropdown, `LOCATIONS` in
`config/constants.py` lists *kinds* of places (Railway Station, Shopping Mall,
Park / Playground, Public Transport...). The exact spot (area, street, shop or
platform) goes in the free-text "Exact spot" field, which is also indexed for
keyword search. Edit `config/constants.py` to change the categories or places.

## Project layout

```
main.py                 entry point
config/                 settings from .env, constants (categories, kinds of places)
data_structures/        HashTable, Queue, HistoryLinkedList (written from scratch)
models/                 dataclasses for rows
repositories/           all SQL
cloud/                  AWS S3
auth/                   Google OAuth + Firebase Auth, saved session
services/               business logic
ui/                     Flet app: theme, widgets, components, screens
database/               schema.sql, seed.sql, setup_db.py
tests/                  pytest
docs/                   AWS and Firebase setup steps
```
