"""Fixed lists used across the app. Edit LOCATIONS to match your city."""

APP_NAME = "FindIt"
APP_TAGLINE = "Smart lost & found"

CATEGORIES = [
    "Electronics",
    "ID & Cards",
    "Wallet & Money",
    "Keys",
    "Books & Notes",
    "Bags",
    "Clothing",
    "Bottles & Lunch",
    "Stationery",
    "Accessories",
    "Other",
]

# Kinds of places in the city. The exact spot (area, street, shop name) is typed
# in the free-text "location_detail" field, so this list stays short enough for a
# dropdown and for matching lost reports with found reports.
LOCATIONS = [
    "Railway Station",
    "Bus Terminal",
    "Airport",
    "Public Transport (bus / metro / train)",
    "Taxi / Ride-hailing",
    "Shopping Mall",
    "Market / Bazaar",
    "Restaurant / Cafe",
    "Park / Playground",
    "Hospital / Clinic",
    "School / College / University",
    "Office / Workplace",
    "Place of Worship",
    "Hotel",
    "Cinema / Stadium / Event",
    "Street / Main Road",
    "Residential Area",
    "Other",
]

# Item status
STATUS_AVAILABLE = "available"   # still with the finder, anyone can claim
STATUS_CLAIMED = "claimed"       # finder accepted a claim, hand-over pending
STATUS_RETURNED = "returned"     # owner has it back

# Claim status
CLAIM_PENDING = "pending"
CLAIM_ACCEPTED = "accepted"
CLAIM_REJECTED = "rejected"

# History event types (nodes of the linked list)
EVENT_POSTED = "posted"
EVENT_CLAIM_REQUESTED = "claim_requested"
EVENT_CLAIM_ACCEPTED = "claim_accepted"
EVENT_CLAIM_REJECTED = "claim_rejected"
EVENT_REOPENED = "reopened"
EVENT_RETURNED = "returned"

EVENT_LABELS = {
    EVENT_POSTED: "Posted",
    EVENT_CLAIM_REQUESTED: "Claim requested",
    EVENT_CLAIM_ACCEPTED: "Claim accepted",
    EVENT_CLAIM_REJECTED: "Claim rejected",
    EVENT_REOPENED: "Reopened",
    EVENT_RETURNED: "Returned to owner",
}

# Lost-alert matching: a found item is suggested when its score reaches this
MATCH_THRESHOLD = 50
