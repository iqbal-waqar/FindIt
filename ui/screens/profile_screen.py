"""Account details, activity summary and contact settings."""
import flet as ft

from config.settings import settings
from repositories import lost_alert_repository, user_repository
from services import auth_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, safe

_ON_BRAND = "#FFFFFF"
_ON_BRAND_MUTED = ft.Colors.with_opacity(0.78, "#FFFFFF")


class ProfileScreen(Screen):
    nav_key = "profile"

    def __init__(self, app):
        super().__init__(app)
        self.phone = w.text_field("e.g. 0300 1234567", value=self.user.phone,
                                  prefix_icon=ft.Icons.PHONE_OUTLINED, on_submit=self.save_phone)
        self.stats_row = ft.Row(spacing=14)
        self.stats_row.controls = [self._tile_placeholder() for _ in range(4)]

    def _tile_placeholder(self):
        return ft.Container(expand=True, height=84, bgcolor=t.SURFACE_ALT, border_radius=16)

    def _tile(self, value, label, icon, bg, fg):
        return w.stat_tile(value, label, icon, bg, fg)

    def _header(self):
        user = self.user
        avatar = ft.Container(
            content=w.text(user.initials, 30, t.BOLD, t.PRIMARY_DARK),
            bgcolor=_ON_BRAND, width=84, height=84, border_radius=42, alignment=ft.Alignment.CENTER,
            shadow=t.lifted_shadow(),
        )

        async def sign_out(e):
            await self.app.logout()

        sign_out_button = ft.Button(
            content="Sign out", icon=ft.Icons.LOGOUT, height=42, on_click=sign_out,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.DEFAULT: ft.Colors.with_opacity(0.14, "#FFFFFF"),
                         ft.ControlState.HOVERED: ft.Colors.with_opacity(0.24, "#FFFFFF")},
                color=_ON_BRAND, elevation=0,
                shape=ft.RoundedRectangleBorder(radius=12),
                side=ft.BorderSide(1, ft.Colors.with_opacity(0.35, "#FFFFFF")),
                padding=ft.Padding.symmetric(horizontal=16, vertical=0),
                text_style=ft.TextStyle(size=14, weight=t.SEMI),
            ),
        )
        pills = [w.pill(settings.city_name or "Your city", ft.Colors.with_opacity(0.16, "#FFFFFF"),
                        _ON_BRAND, ft.Icons.LOCATION_CITY)]
        if user.phone:
            pills.append(w.pill(user.phone, ft.Colors.with_opacity(0.16, "#FFFFFF"), _ON_BRAND,
                                ft.Icons.PHONE_OUTLINED))

        decor = [
            ft.Container(width=260, height=260, border_radius=130, right=-90, top=-120,
                         bgcolor=ft.Colors.with_opacity(0.08, "#FFFFFF")),
            ft.Container(width=120, height=120, border_radius=60, right=200, bottom=-60,
                         bgcolor=ft.Colors.with_opacity(0.10, t.ACCENT_BRIGHT)),
        ]
        content = ft.Row(
            [
                avatar,
                ft.Column(
                    [w.text(user.name, 24, t.BOLD, _ON_BRAND),
                     w.text(user.email, 14, color=_ON_BRAND_MUTED),
                     ft.Row(pills, spacing=8, wrap=True)],
                    spacing=4, expand=True),
                sign_out_button,
            ],
            spacing=22, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.Container(
            gradient=t.brand_gradient(),
            border_radius=t.RADIUS + 4,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            shadow=t.soft_shadow(),
            content=ft.Stack(decor + [ft.Container(content, padding=ft.Padding.symmetric(horizontal=28, vertical=26))]),
        )

    def _contact_card(self):
        return w.card(
            ft.Column(
                [
                    ft.Row([ft.Icon(ft.Icons.CONTACT_PHONE_OUTLINED, size=20, color=t.PRIMARY),
                            w.subheading("Contact details")], spacing=10),
                    w.muted("Your phone or WhatsApp number is offered as the default contact when you "
                            "post a found item, and shown to the finder when you send a claim.", 13),
                    ft.Row([ft.Container(self.phone, expand=True),
                            w.primary_button("Save", ft.Icons.CHECK, on_click=self.save_phone)], spacing=10),
                ],
                spacing=14, tight=True),
            expand=1,
        )

    def _shortcut(self, icon, title, subtitle, target):
        return ft.Container(
            content=ft.Row(
                [ft.Container(ft.Icon(icon, size=20, color=t.PRIMARY), bgcolor=t.PRIMARY_SOFT,
                              width=42, height=42, border_radius=12, alignment=ft.Alignment.CENTER),
                 ft.Column([w.text(title, 14, t.SEMI), w.muted(subtitle, 12)], spacing=1, expand=True),
                 ft.Icon(ft.Icons.CHEVRON_RIGHT, size=20, color=t.FAINT)],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=t.SURFACE_ALT, border=ft.Border.all(1, t.BORDER), border_radius=14,
            padding=ft.Padding.symmetric(horizontal=14, vertical=12), ink=True,
            on_click=lambda e: self.app.navigate(target),
        )

    def _shortcuts_card(self):
        return w.card(
            ft.Column(
                [
                    ft.Row([ft.Icon(ft.Icons.BOLT_OUTLINED, size=20, color=t.PRIMARY),
                            w.subheading("Your activity")], spacing=10),
                    self._shortcut(ft.Icons.INVENTORY_2_OUTLINED, "My posts",
                                   "Items you found and the claims waiting on them", "my_posts"),
                    self._shortcut(ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED, "My claims",
                                   "Items you said are yours", "my_claims"),
                    self._shortcut(ft.Icons.NOTIFICATIONS_NONE, "Lost alerts",
                                   "Things you are still looking for", "alerts"),
                ],
                spacing=12, tight=True),
            expand=1,
        )

    def build(self):
        header = w.page_header("Profile", "Your account and your activity on FindIt.")
        return ft.Column(
            [header, self._header(), self.stats_row,
             ft.Row([self._contact_card(), self._shortcuts_card()], spacing=18,
                    vertical_alignment=ft.CrossAxisAlignment.START),
             ft.Container(height=20)],
            spacing=18, expand=True, scroll=ft.ScrollMode.AUTO)

    def _fetch(self):
        stats = user_repository.stats(self.user.uid)
        alerts = lost_alert_repository.list_by_user(self.user.uid)
        stats["alerts"] = sum(1 for a in alerts if a.status == "active")
        return stats

    async def load(self):
        stats = await self.app.io(self._fetch)
        self.stats_row.controls = [
            self._tile(stats["posts"], "items posted", ft.Icons.INVENTORY_2_OUTLINED, t.PRIMARY_SOFT, t.PRIMARY),
            self._tile(stats["returned"], "returned to owners", ft.Icons.VERIFIED_OUTLINED, t.SUCCESS_SOFT, t.SUCCESS),
            self._tile(stats["claims"], "claims sent", ft.Icons.FRONT_HAND_OUTLINED, t.ACCENT_SOFT, t.ACCENT),
            self._tile(stats["alerts"], "active lost alerts", ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED, t.INFO_SOFT, t.INFO),
        ]
        self.page.update()

    @safe
    async def save_phone(self, e=None):
        await self.app.io(auth_service.update_phone, self.phone.value)
        self.app.toast("Phone number saved", "success")
        self.app.navigate("profile")
