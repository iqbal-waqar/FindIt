"""Card for one found item in the feed grid."""
import flet as ft

from ui import theme as t
from ui import widgets as w
from utils.time_utils import time_ago


def _hovering(e):
    return e.data in (True, "true")


def item_card(app, item, footer=None, back="feed"):
    """footer: optional control shown at the bottom (e.g. "2 claims waiting")."""
    picture = ft.Stack(
        [
            w.photo(app, item.image_key, item.category, max_side=640),
            ft.Container(gradient=t.photo_overlay(), left=0, right=0, bottom=0, height=70),
            ft.Container(w.status_pill(item.status), top=10, left=10),
            ft.Container(w.category_pill(item.category), bottom=10, left=10),
        ],
        fit=ft.StackFit.EXPAND,
        expand=True,
    )
    details = [
        w.one_line(item.title, 15, t.SEMI),
        w.icon_line(ft.Icons.PLACE_OUTLINED, item.full_location),
        ft.Row(
            [w.avatar(item.finder_name, 10),
             ft.Container(w.one_line(item.finder_name, 12, color=t.MUTED), expand=True),
             w.text(time_ago(item.created_at), 12, color=t.FAINT)],
            spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
    ]
    if footer is not None:
        details.append(footer)

    card = ft.Container(
        content=ft.Column(
            [picture, ft.Container(ft.Column(details, spacing=6, tight=True),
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
        scale=1.0,
        animate_scale=t.hover_animation(),
        on_click=lambda e: app.navigate("item", item_id=item.item_id, back=back),
    )

    def on_hover(e):
        card.scale = 1.025 if _hovering(e) else 1.0
        card.shadow = t.lifted_shadow() if _hovering(e) else t.soft_shadow()
        card.border = ft.Border.all(1, t.PRIMARY_SOFT if _hovering(e) else t.BORDER)
        card.update()

    card.on_hover = on_hover
    return card


def item_grid(controls=None):
    return ft.GridView(
        controls=controls or [],
        max_extent=300,
        child_aspect_ratio=0.80,
        spacing=20,
        run_spacing=20,
        padding=ft.Padding.only(left=4, right=8, top=6, bottom=26),
        expand=True,
    )
