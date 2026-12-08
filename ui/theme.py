"""Light theme: colours, font weights and per-category icons."""
import flet as ft

# Surfaces
BG = "#F5F7F8"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F9FAFB"
BORDER = "#E5E8EC"

# Brand
PRIMARY = "#0F766E"
PRIMARY_DARK = "#0B5E58"
PRIMARY_SOFT = "#E3F3F0"
ACCENT = "#B45309"
ACCENT_SOFT = "#FEF3D7"

# Text
TEXT = "#16202A"
MUTED = "#66727F"
FAINT = "#98A2AD"
ON_PRIMARY = "#FFFFFF"

# States
SUCCESS = "#15803D"
SUCCESS_SOFT = "#E3F6E8"
DANGER = "#C81E1E"
DANGER_SOFT = "#FDE8E8"
INFO = "#33539E"
INFO_SOFT = "#E8EEF9"

MEDIUM = ft.FontWeight.W_500
SEMI = ft.FontWeight.W_600
BOLD = ft.FontWeight.W_700

RADIUS = 16
RADIUS_SMALL = 10

# category -> (icon, soft background, icon colour)
_CATEGORY_STYLES = {
    "Electronics": (ft.Icons.DEVICES_OTHER, "#E8EEF9", "#33539E"),
    "ID & Cards": (ft.Icons.BADGE_OUTLINED, "#E3F3F0", "#0F766E"),
    "Wallet & Money": (ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED, "#FEF3D7", "#B45309"),
    "Keys": (ft.Icons.KEY, "#FDEBDD", "#B4531F"),
    "Books & Notes": (ft.Icons.MENU_BOOK, "#EEE9FB", "#5B3FB5"),
    "Bags": (ft.Icons.BACKPACK_OUTLINED, "#E6F4EA", "#2C7A44"),
    "Clothing": (ft.Icons.CHECKROOM, "#FCE8F0", "#AD2D62"),
    "Bottles & Lunch": (ft.Icons.LOCAL_DRINK_OUTLINED, "#E1F3FA", "#136C8E"),
    "Stationery": (ft.Icons.EDIT_OUTLINED, "#F3F0E3", "#7A6A16"),
    "Accessories": (ft.Icons.WATCH_OUTLINED, "#EDEFF2", "#4A5663"),
}
_DEFAULT_STYLE = (ft.Icons.CATEGORY_OUTLINED, "#EDEFF2", "#4A5663")


def category_style(category):
    return _CATEGORY_STYLES.get(category, _DEFAULT_STYLE)


# item status -> (label, background, text colour)
STATUS_STYLES = {
    "available": ("Available", SUCCESS_SOFT, SUCCESS),
    "claimed": ("Claim accepted", ACCENT_SOFT, ACCENT),
    "returned": ("Returned", INFO_SOFT, INFO),
}

# claim status -> (label, background, text colour)
CLAIM_STYLES = {
    "pending": ("Waiting for finder", ACCENT_SOFT, ACCENT),
    "accepted": ("Accepted", SUCCESS_SOFT, SUCCESS),
    "rejected": ("Not accepted", DANGER_SOFT, DANGER),
}


def soft_shadow():
    return ft.BoxShadow(
        blur_radius=18,
        spread_radius=0,
        color=ft.Colors.with_opacity(0.05, "#0F172A"),
        offset=ft.Offset(0, 6),
    )
