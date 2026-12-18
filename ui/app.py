"""Application shell: window setup, navigation between screens, messages."""
import asyncio

import flet as ft

from config.constants import APP_NAME, APP_TAGLINE
from config.settings import settings
from repositories import db_connection
from services import alert_service, auth_service
from ui import theme as t
from ui import widgets as w
from ui.base import friendly_error, log
from ui.components.sidebar import Sidebar


class FindItApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.user = None
        self.sidebar = None
        self.root = ft.Container(expand=True, bgcolor=t.BG)
        self.content = ft.Container(
            expand=True, padding=ft.Padding.only(left=32, right=32, top=26, bottom=0)
        )

        page.title = f"{APP_NAME} - {APP_TAGLINE}" + (
            f" - {settings.city_name}" if settings.city_name else "")
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=t.PRIMARY)
        page.bgcolor = t.BG
        page.padding = 0
        page.spacing = 0
        page.window.width = 1280
        page.window.height = 820
        page.window.min_width = 1080
        page.window.min_height = 700
        icon_path = w.LOGO_DIR / "findit-mark.png"
        if icon_path.exists():
            try:
                page.window.icon = str(icon_path)
            except Exception:
                pass
        page.add(self.root)

    async def io(self, function, *args):
        """Run blocking work (MySQL, S3, Firebase) off the UI loop."""
        return await asyncio.to_thread(function, *args)

    def toast(self, message, kind="info"):
        background = {"info": t.TEXT, "success": t.SUCCESS, "error": t.DANGER}.get(kind, t.TEXT)
        self.page.show_dialog(ft.SnackBar(
            content=ft.Text(message, color="#FFFFFF", size=14, weight=t.MEDIUM),
            bgcolor=background,
            behavior=ft.SnackBarBehavior.FLOATING,
            width=440,
            duration=ft.Duration(milliseconds=3800),
            shape=ft.RoundedRectangleBorder(radius=12),
        ))
        self.page.update()

    def open_dialog(self, dialog):
        self.page.show_dialog(dialog)
        self.page.update()

    def close_dialog(self, dialog):
        dialog.open = False
        self.page.update()

    def confirm(self, title, message, confirm_label, on_confirm, danger=False):
        """Small yes/no dialog. on_confirm is an async function with no arguments."""
        async def accepted(e):
            self.close_dialog(dialog)
            await on_confirm()

        make_button = w.danger_button if danger else w.primary_button
        dialog = ft.AlertDialog(
            modal=True,
            bgcolor=t.SURFACE,
            shape=ft.RoundedRectangleBorder(radius=18),
            title=w.text(title, 18, t.BOLD),
            content=ft.Container(w.muted(message, 14), width=380),
            actions=[
                w.outline_button("Cancel", on_click=lambda e: self.close_dialog(dialog)),
                make_button(confirm_label, on_click=accepted),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.open_dialog(dialog)

    def _show_full(self, control):
        self.root.content = control
        self.page.update()

    async def start(self):
        self._show_full(ft.Container(
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                [w.logo_full(180),
                 ft.ProgressRing(width=26, height=26, stroke_width=3, color=t.PRIMARY),
                 w.muted("Connecting to the database...")],
                spacing=16, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        ))
        try:
            user = await self.io(self._bootstrap)
        except Exception as error:
            log.exception("Start-up failed")
            self._show_setup_error(error)
            return
        if user:
            self.enter(user)
        else:
            self.show_login()

    @staticmethod
    def _bootstrap():
        db_connection.test_connection()
        return auth_service.restore_session()

    def _show_setup_error(self, error):
        async def retry(e):
            await self.start()

        details = str(error) or type(error).__name__
        self._show_full(ft.Container(
            alignment=ft.Alignment.CENTER,
            content=w.card(
                ft.Column(
                    [
                        ft.Icon(ft.Icons.STORAGE, size=36, color=t.ACCENT),
                        w.text("Database is not ready", 20, t.BOLD),
                        w.muted(
                            f"FindIt could not connect to MySQL at {settings.db_host}:"
                            f"{settings.db_port} (database \"{settings.db_name}\").", 14),
                        w.notice(details[:300], "error"),
                        w.muted("1. Copy .env.example to .env and fill in the DB_ values.\n"
                                "2. Run:  python database/setup_db.py --seed\n"
                                "3. Press Retry.", 13),
                        w.primary_button("Retry", ft.Icons.REFRESH, on_click=retry),
                    ],
                    spacing=14, tight=True),
                width=540, padding=30),
        ))

    def show_login(self):
        from ui.screens.login_screen import LoginScreen

        self.user = None
        self._show_full(LoginScreen(self).build())

    def enter(self, user):
        self.user = user
        self.sidebar = Sidebar(self)
        self.root.content = ft.Row(
            [self.sidebar.control, self.content],
            spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.navigate("feed")

    async def logout(self):
        await self.io(auth_service.logout)
        self.show_login()

    def navigate(self, name, **params):
        from ui.screens import SCREENS

        screen = SCREENS[name](self, **params)
        self.sidebar.set_active(screen.nav_key)
        self.content.content = screen.build()
        self.page.update()
        self.page.run_task(self._load, screen)

    async def _load(self, screen):
        try:
            await screen.load()
            await self.refresh_badges()
        except Exception as error:
            log.exception("Loading %s failed", type(screen).__name__)
            self.toast(friendly_error(error), "error")
        self.page.update()

    async def refresh_badges(self):
        if self.user is None or self.sidebar is None:
            return
        count = await self.io(alert_service.unseen_count, self.user)
        self.sidebar.set_badge("alerts", count)
        self.page.update()
