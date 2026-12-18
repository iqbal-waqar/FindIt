"""Left navigation bar."""
import flet as ft

from config.constants import APP_NAME, APP_TAGLINE
from config.settings import settings
from ui import theme as t
from ui import widgets as w

NAV_ITEMS = [
    ("feed", "Feed", ft.Icons.DYNAMIC_FEED_OUTLINED),
    ("post", "Post found item", ft.Icons.ADD_CIRCLE_OUTLINE),
    ("my_posts", "My posts", ft.Icons.INVENTORY_2_OUTLINED),
    ("my_claims", "My claims", ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED),
    ("alerts", "Lost alerts", ft.Icons.NOTIFICATIONS_NONE),
    ("profile", "Profile", ft.Icons.PERSON_OUTLINE),
]


class Sidebar:
    def __init__(self, app):
        self.app = app
        self._rows = {}
        self._badges = {}
        self.control = self._build()

    def _nav_row(self, key, label, icon):
        icon_control = ft.Icon(icon, size=20, color=t.MUTED)
        label_control = w.text(label, 14, t.MEDIUM, t.MUTED)
        badge = ft.Container(
            content=w.text("0", 11, t.BOLD, t.ON_PRIMARY),
            bgcolor=t.ACCENT, border_radius=10, visible=False,
            padding=ft.Padding.symmetric(horizontal=7, vertical=2),
        )
        row = ft.Container(
            content=ft.Row([icon_control, ft.Container(label_control, expand=True), badge], spacing=12),
            padding=ft.Padding.symmetric(horizontal=14, vertical=11),
            border_radius=12,
            ink=True,
            animate=t.hover_animation(),
            on_click=lambda e: self.app.navigate(key),
        )
        self._rows[key] = (row, icon_control, label_control)
        self._badges[key] = badge
        return row

    def _build(self):
        user = self.app.user
        logo = ft.Row(
            [
                w.logo_mark(42),
                ft.Column([w.text(APP_NAME, 19, t.BOLD), w.muted(APP_TAGLINE, 11)], spacing=0),
            ],
            spacing=12,
        )

        async def sign_out(e):
            await self.app.logout()

        account = ft.Container(
            content=ft.Row(
                [
                    w.avatar(user, 18),
                    ft.Column([w.one_line(user.name, 13, t.SEMI), w.one_line(user.email, 11, color=t.MUTED)],
                              spacing=0, expand=True),
                    ft.IconButton(icon=ft.Icons.LOGOUT, icon_size=18, icon_color=t.MUTED,
                                  tooltip="Sign out", on_click=sign_out),
                ],
                spacing=10),
            padding=ft.Padding.only(left=12, right=4, top=8, bottom=8),
            bgcolor=t.SURFACE_ALT,
            border_radius=14,
            border=ft.Border.all(1, t.BORDER),
        )
        city = ft.Row(
            [ft.Icon(ft.Icons.LOCATION_CITY, size=14, color=t.FAINT),
             w.text(settings.city_name or "Your city", 12, t.MEDIUM, t.FAINT)],
            spacing=6,
        )

        nav = ft.Column([self._nav_row(*item) for item in NAV_ITEMS], spacing=4)
        return ft.Container(
            width=248,
            bgcolor=t.SURFACE,
            border=ft.Border.only(right=ft.BorderSide(1, t.BORDER)),
            padding=ft.Padding.only(left=16, right=16, top=22, bottom=16),
            content=ft.Column(
                [
                    ft.Container(logo, padding=ft.Padding.only(left=6, bottom=22)),
                    nav,
                    ft.Container(expand=True),
                    ft.Container(city, padding=ft.Padding.only(left=8, bottom=10)),
                    account,
                ],
                spacing=0),
        )

    def set_active(self, active_key):
        for key, (row, icon, label) in self._rows.items():
            selected = key == active_key
            row.bgcolor = t.PRIMARY_SOFT if selected else None
            icon.color = t.PRIMARY if selected else t.MUTED
            label.color = t.PRIMARY_DARK if selected else t.MUTED
            label.weight = t.SEMI if selected else t.MEDIUM

    def set_badge(self, key, count):
        badge = self._badges[key]
        badge.visible = count > 0
        badge.content.value = str(count)
