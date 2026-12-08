"""Account details, activity numbers and live data-structure statistics."""
import flet as ft

from cloud import s3_service
from config.settings import settings
from repositories import user_repository
from services import auth_service, index_service, match_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, safe


class ProfileScreen(Screen):
    nav_key = "profile"

    def __init__(self, app):
        super().__init__(app)
        self.phone = w.text_field("e.g. 0300 1234567", value=self.user.phone, on_submit=self.save_phone)
        self.stats_row = ft.Row(spacing=14)
        self.structures = ft.Column(spacing=10, tight=True)

    def _tile(self, value, label, icon):
        return ft.Container(
            content=ft.Row(
                [ft.Container(ft.Icon(icon, size=20, color=t.PRIMARY), bgcolor=t.PRIMARY_SOFT,
                              width=42, height=42, border_radius=12, alignment=ft.Alignment.CENTER),
                 ft.Column([w.text(value, 22, t.BOLD), w.muted(label, 12)], spacing=0)],
                spacing=12),
            bgcolor=t.SURFACE_ALT, border=ft.Border.all(1, t.BORDER),
            border_radius=14, padding=14, expand=True,
        )

    def _kv(self, label, value):
        return ft.Row([w.muted(label, 13), ft.Container(expand=True), w.text(value, 13, t.SEMI)])

    def build(self):
        user = self.user
        header = w.page_header("Profile", "Your account and how FindIt is running.")

        async def sign_out(e):
            await self.app.logout()

        account = w.card(
            ft.Column(
                [
                    ft.Row([w.avatar(user, 30),
                            ft.Column([w.text(user.name, 20, t.BOLD), w.muted(user.email, 14)],
                                      spacing=2, expand=True),
                            w.outline_button("Sign out", ft.Icons.LOGOUT, on_click=sign_out)],
                           spacing=16),
                    self.stats_row,
                    w.divider(),
                    w.labeled("Phone / WhatsApp number", ft.Row(
                        [ft.Container(self.phone, expand=True),
                         w.soft_button("Save", ft.Icons.CHECK, on_click=self.save_phone)], spacing=10),
                        "Used as the default contact when you post a found item."),
                ],
                spacing=18, tight=True),
        )

        auth_mode = "Google via Firebase" if settings.google_login_configured else "Not configured"
        if settings.auth_dev_mode:
            auth_mode += " + developer sign-in"
        system = w.card(
            ft.Column(
                [
                    w.subheading("System"),
                    self._kv("MySQL database", f"{settings.db_name} @ {settings.db_host}"),
                    self._kv("Photo storage", s3_service.storage_mode()
                             + (f" ({settings.s3_bucket})" if settings.s3_configured else "")),
                    self._kv("Sign-in", auth_mode),
                    self._kv("Email domain rule", "@" + settings.allowed_email_domain
                             if settings.allowed_email_domain else "Any Google account"),
                ],
                spacing=12, tight=True),
            expand=1,
        )
        structures = w.card(
            ft.Column([w.subheading("Data structures (live)"), self.structures], spacing=12, tight=True),
            expand=1,
        )

        return ft.Column(
            [header, account,
             ft.Row([system, structures], spacing=18, vertical_alignment=ft.CrossAxisAlignment.START),
             ft.Container(height=20)],
            spacing=18, expand=True, scroll=ft.ScrollMode.AUTO)

    async def load(self):
        stats = await self.app.io(user_repository.stats, self.user.uid)
        self.stats_row.controls = [
            self._tile(stats["posts"], "items posted", ft.Icons.INVENTORY_2_OUTLINED),
            self._tile(stats["returned"], "returned to owners", ft.Icons.VERIFIED_OUTLINED),
            self._tile(stats["claims"], "claims sent", ft.Icons.FRONT_HAND_OUTLINED),
        ]
        await self.app.io(index_service.ensure_loaded)
        index = index_service.index.stats()
        keys, items = index["index"], index["items"]
        self.structures.controls = [
            w.text("Hash table - search index", 13, t.SEMI, t.PRIMARY_DARK),
            self._kv("Keys (keywords, categories, places)", keys["keys"]),
            self._kv("Buckets / load factor", f"{keys['buckets']} / {keys['load_factor']}"),
            self._kv("Longest collision chain", keys["longest_chain"]),
            self._kv("Items cached by id", items["keys"]),
            w.divider(),
            w.text("Queue - match requests", 13, t.SEMI, t.PRIMARY_DARK),
            self._kv("Waiting right now", match_service.queue_size()),
            w.divider(),
            w.text("Linked list - item history", 13, t.SEMI, t.PRIMARY_DARK),
            w.muted("Open any item to see its history list, one node per event.", 13),
        ]
        self.page.update()

    @safe
    async def save_phone(self, e=None):
        await self.app.io(auth_service.update_phone, self.phone.value)
        self.app.toast("Phone number saved", "success")
