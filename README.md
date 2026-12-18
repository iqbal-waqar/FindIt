<p align="center">
  <img src="assets/logo/findit-logo.png" alt="FindIt logo" width="150">
</p>

# FindIt - Smart Lost & Found System

A Data Structures course project: a desktop lost-and-found app for a whole city
(configured for Sahiwal). People report what they found or what they lost, and
FindIt matches the reports using categories, kinds of places and keywords.

Three data structures written from scratch do the real work:

| Data structure | File | What it does in FindIt |
|---|---|---|
| **Hash table** (separate chaining, auto-resize) | `data_structures/hash_table.py` | The search index behind the feed. Keys like `kw:wallet`, `cat:keys`, `loc:railway-station` map to item ids, so a search is a handful of O(1) lookups instead of scanning every row. |
| **Queue** (linked, FIFO) | `data_structures/linked_queue.py` | Claims on an item are reviewed first come, first served. Match requests for lost alerts also wait in a queue and are processed in order. |
| **Linked list** | `data_structures/linked_list.py` | Every item has a history (posted, claim requested, accepted, returned...). It is stored as a linked list and the item page walks it node by node to draw the timeline. |

The rest of the stack: Python 3.10+, Flet 1.x for the UI, MySQL (any MySQL 8
server: local, AWS RDS or TiDB Cloud) for data, AWS S3 for photos and Firebase
Authentication for Google sign-in.

## Features

- **Feed** of found items with live search, category chips, place and availability
  filters, and a small readout of how many hash-index lookups the search took.
- **Post a found item** with a photo, the kind of place, the exact spot, the date
  and a contact. Photos are compressed and uploaded to S3.
- **Item page** with the photo, details, finder contact, the claim queue (for the
  finder) and the history timeline.
- **Claims**: an owner presses "This is mine!" and writes a proof message. The
  finder sees claims oldest first, accepts one, then marks the item returned.
- **Lost alerts**: describe what you lost. Each new found item is scored against
  active alerts (category 40 + place 30 + keyword overlap 30, out of 100) and
  matches of 50 or more appear under the alert with their score.
- **My posts / My claims / Profile** with summary tiles for your activity.
- **Google sign-in** through Firebase, or a developer sign-in form while testing.

## Screens

Login, Feed, Post found item, Item details, My posts, My claims, Lost alerts, Profile.

## 1. Install

```bash
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Linux only: the photo chooser needs `zenity` (`sudo apt install zenity`). If the
window does not open, install the Flet Linux prerequisites listed at
https://flet.dev/docs/getting-started/installation

Linux only, optional: `python scripts/install_linux_icon.py` shows the FindIt logo
in the dock instead of Flet's default gear and adds FindIt to the app launcher.
`--remove` undoes it.

## 2. Configure

```bash
cp .env.example .env
```

Fill in `.env`:

| Setting | Required | Notes |
|---|---|---|
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | yes | Any MySQL 8 server. TLS is turned on automatically for TiDB Cloud hosts; set `DB_SSL=true` to force it for others. |
| `CITY_NAME` | no | Shown in the window title, sidebar and login screen. |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `S3_BUCKET_NAME` | no | Photos go to this private bucket. Leave empty to store them in `local_uploads/` while developing. See `docs/aws_setup.md`. |
| `FIREBASE_WEB_API_KEY`, `GOOGLE_OAUTH_CLIENT_PATH` | no | Google sign-in. See `docs/firebase_setup.md`. |
| `ALLOWED_EMAIL_DOMAIN` | no | Leave empty so anyone can sign in. |
| `AUTH_DEV_MODE` | no | `true` shows a name/email sign-in form for testing. Set `false` for the demo. |

`.env` and `credentials/*.json` are git-ignored. Never commit them.

## 3. Create the database

```bash
python database/setup_db.py --seed     # creates the 6 tables; --seed adds 8 demo items
python database/seed_images.py         # optional: real Creative Commons photos for the demo items
```

Tables: `users`, `items`, `claims`, `item_history`, `lost_alerts`, `matches`
(see `database/schema.sql`). The photo script picks a freely licensed picture for
each demo item from Openverse and Wikipedia, compresses it like a normal upload,
stores it in S3 (or `local_uploads/`) and writes the credits to
`database/demo_image_credits.md`.

## 4. Run

```bash
python main.py
```

## Android APK

Every push to `main` runs the **Build Android APK** workflow (`.github/workflows/build-apk.yml`),
which packages the app with `flet build apk` and attaches `FindIt.apk` to the
[apk release](../../releases/tag/apk) and to the workflow run's artifacts.

The APK needs the same `.env` values as the desktop app. Put the whole content of
your `.env` into a repository secret named `FINDIT_ENV` (Settings > Secrets and
variables > Actions). Use `AUTH_DEV_MODE=true` for the phone: Google sign-in uses a
desktop browser flow that does not run on Android.

To build locally instead (needs Flutter, the Android SDK and JDK 17):

```bash
flet build apk --include .env
```

## 5. Tests

```bash
python -m pytest -q
```

17 tests: the three data structures on their own, plus the full flow
(post, search, claim queue, accept and reopen, history, lost-alert matching,
delete) against an in-memory fake database, so no MySQL or AWS is needed.

## How a report flows through the app

1. The finder fills the form. The photo is compressed and uploaded to **S3**.
2. The item row is saved in **MySQL**, and a "Posted" node starts its **linked list** history.
3. Its keywords, category and kind of place are inserted into the **hash table** index.
4. A match request is put in the **queue**. The matcher dequeues it, scores the item
   against every active lost alert and stores the matches.
5. Owners send claims. The finder reviews them from the claim **queue**, oldest first.
6. Accept, hand over, "Mark as returned". Each step is appended to the history list.

## Places

A city has far too many places for a dropdown, so `LOCATIONS` in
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
repositories/           all SQL, connection pool
services/               business logic: index, feed, posts, claims, matching, history, auth
cloud/                  AWS S3 upload / download
auth/                   Google OAuth + Firebase Auth, saved session
utils/                  tokenizer, match scoring, image resizing, validators, logger
ui/                     Flet app: theme, widgets, components, screens
database/               schema.sql, seed.sql, setup_db.py, seed_images.py
tests/                  pytest
scripts/                Linux dock icon installer
assets/logo/            logo PNGs and the script that draws them
docs/                   AWS and Firebase setup steps
```

## Privacy

See `PRIVACY.md`. Contact details on an item are shown only to signed-in users.
