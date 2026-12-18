"""Light theme: colours, font weights and per-category icons."""
import flet as ft

BG = "#F5F7F8"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F9FAFB"
BORDER = "#E5E8EC"

PRIMARY = "#0F766E"
PRIMARY_DARK = "#0B5E58"
PRIMARY_DEEP = "#074440"
PRIMARY_SOFT = "#E3F3F0"
ACCENT = "#B45309"
ACCENT_BRIGHT = "#F59E0B"
ACCENT_SOFT = "#FEF3D7"

TEXT = "#16202A"
MUTED = "#66727F"
FAINT = "#98A2AD"
ON_PRIMARY = "#FFFFFF"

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


STATUS_STYLES = {
    "available": ("Available", SUCCESS_SOFT, SUCCESS),
    "claimed": ("Claim accepted", ACCENT_SOFT, ACCENT),
    "returned": ("Returned", INFO_SOFT, INFO),
}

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


def lifted_shadow():
    """Stronger shadow used when a card is hovered."""
    return ft.BoxShadow(
        blur_radius=28,
        spread_radius=0,
        color=ft.Colors.with_opacity(0.14, "#0F172A"),
        offset=ft.Offset(0, 12),
    )


def brand_gradient():
    """Diagonal teal gradient, the same one used in the logo."""
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_LEFT,
        end=ft.Alignment.BOTTOM_RIGHT,
        colors=[PRIMARY, PRIMARY_DEEP],
    )


def photo_overlay():
    """Transparent-to-dark fade drawn over item photos so text stays readable."""
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_CENTER,
        end=ft.Alignment.BOTTOM_CENTER,
        colors=[ft.Colors.with_opacity(0.0, "#000000"), ft.Colors.with_opacity(0.55, "#000000")],
    )


def hover_animation():
    return ft.Animation(160, ft.AnimationCurve.EASE_OUT)
