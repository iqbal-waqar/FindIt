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

STATUS_AVAILABLE = "available"
STATUS_CLAIMED = "claimed"
STATUS_RETURNED = "returned"

CLAIM_ACCEPTED = "accepted"
CLAIM_REJECTED = "rejected"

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

MATCH_THRESHOLD = 50
