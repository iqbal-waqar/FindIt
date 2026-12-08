"""Card for one found item in the feed grid."""
import flet as ft

from ui import theme as t
from ui import widgets as w
from utils.time_utils import time_ago


def item_card(app, item, footer=None, back="feed"):
    """footer: optional control shown at the bottom (e.g. "2 claims waiting")."""
    picture = ft.Stack(
        [
            w.photo(app, item.image_key, item.category, max_side=640),
            ft.Container(w.status_pill(item.status), top=10, left=10),
        ],
        fit=ft.StackFit.EXPAND,
        expand=True,
    )
    details = [
        w.one_line(item.title, 15, t.SEMI),
        w.icon_line(ft.Icons.PLACE_OUTLINED, f"Found at {item.full_location}"),
        w.icon_line(ft.Icons.ACCESS_TIME, f"{time_ago(item.created_at)}  -  {item.finder_name}",
                    12, t.FAINT),
    ]
    if footer is not None:
        details.append(footer)

    return ft.Container(
        content=ft.Column(
            [picture, ft.Container(ft.Column(details, spacing=5, tight=True),
                                   padding=ft.Padding.symmetric(horizontal=14, vertical=12))],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        bgcolor=t.SURFACE,
        border_radius=t.RADIUS,
        border=ft.Border.all(1, t.BORDER),
        shadow=t.soft_shadow(),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        ink=True,
        tooltip="Open details",
        on_click=lambda e: app.navigate("item", item_id=item.item_id, back=back),
    )


def item_grid(controls=None):
    return ft.GridView(
        controls=controls or [],
        max_extent=300,
        child_aspect_ratio=0.82,
        spacing=18,
        run_spacing=18,
        padding=ft.Padding.only(bottom=26, right=6),
        expand=True,
    )
