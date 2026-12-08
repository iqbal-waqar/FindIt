"""Sign-in screen: Google (through Firebase) and an optional developer sign-in."""
import flet as ft

from config.constants import APP_NAME
from config.settings import settings
from services import auth_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, friendly_error, log


class LoginScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.error = ft.Container(visible=False)
        self.status = ft.Container(visible=False)
        self.google_button = None
        self.dev_name = w.text_field("Your name")
        self.dev_email = w.text_field("you@example.com", on_submit=self.dev_sign_in)
        self.dev_button = w.soft_button("Continue", ft.Icons.ARROW_FORWARD, on_click=self.dev_sign_in)

    # ---------- layout ----------
    def _feature(self, icon, title, subtitle):
        return ft.Row(
            [
                ft.Container(ft.Icon(icon, size=20, color=t.PRIMARY), bgcolor=t.SURFACE,
                             width=44, height=44, border_radius=14, alignment=ft.Alignment.CENTER),
                ft.Column([w.text(title, 15, t.SEMI, t.PRIMARY_DARK), w.text(subtitle, 13, color="#3F6661")],
                          spacing=1, expand=True),
            ],
            spacing=14,
        )

    def _hero(self):
        return ft.Container(
            expand=5,
            bgcolor=t.PRIMARY_SOFT,
            padding=ft.Padding.symmetric(horizontal=64, vertical=56),
            content=ft.Column(
                [
                    ft.Row(
                        [ft.Container(ft.Icon(ft.Icons.TRAVEL_EXPLORE, size=24, color=t.ON_PRIMARY),
                                      bgcolor=t.PRIMARY, width=46, height=46, border_radius=14,
                                      alignment=ft.Alignment.CENTER),
                         w.text(APP_NAME, 24, t.BOLD, t.PRIMARY_DARK)],
                        spacing=12),
                    ft.Container(expand=True),
                    w.text(f"Lost something in {settings.city_name or 'the city'}?\n"
                           "Someone probably found it.", 38, t.BOLD, t.PRIMARY_DARK),
                    ft.Container(height=10),
                    w.text("People report what they lose and what they find. FindIt matches the "
                           "reports by category, place and keywords so items get back to their owners.",
                           16, color="#3F6661"),
                    ft.Container(height=30),
                    self._feature(ft.Icons.ADD_A_PHOTO_OUTLINED, "Found something?",
                                  "Post a photo, where you found it and how to reach you."),
                    ft.Container(height=14),
                    self._feature(ft.Icons.SEARCH, "Lost something?",
                                  "Search the feed, or report it and get matched automatically."),
                    ft.Container(height=14),
                    self._feature(ft.Icons.FRONT_HAND_OUTLINED, "This is mine!",
                                  "Send a claim with proof and collect your item."),
                    ft.Container(expand=True),
                ],
                spacing=0),
        )

    def _google_button(self):
        self.google_button = ft.Button(
            content=ft.Row(
                [
                    ft.Container(w.text("G", 15, t.BOLD, "#FFFFFF"), bgcolor="#4285F4",
                                 width=26, height=26, border_radius=13, alignment=ft.Alignment.CENTER),
                    w.text("Continue with Google", 15, t.SEMI),
                ],
                spacing=12, tight=True, alignment=ft.MainAxisAlignment.CENTER),
            height=50,
            on_click=self.google_sign_in,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.DEFAULT: t.SURFACE, ft.ControlState.HOVERED: t.SURFACE_ALT},
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=14),
                side=ft.BorderSide(width=1, color=t.BORDER),
            ),
        )
        return self.google_button

    def _panel(self):
        parts = [
            w.heading("Welcome", 30),
            w.muted("Sign in to see what has been found around the city.", 15),
            ft.Container(height=18),
            self._google_button(),
        ]
        if settings.allowed_email_domain:
            parts.append(w.muted(f"Use your @{settings.allowed_email_domain} account.", 12))
        if not settings.google_login_configured:
            parts.append(w.notice(
                "Google sign-in is not set up yet. Add FIREBASE_WEB_API_KEY to .env and the "
                "OAuth client file to credentials/ (see docs/firebase_setup.md).", "warning"))
        parts += [self.status, self.error]

        if settings.auth_dev_mode:
            parts += [
                ft.Container(height=8),
                ft.Row([ft.Container(w.divider(), expand=True), w.muted("developer sign-in", 12),
                        ft.Container(w.divider(), expand=True)], spacing=12),
                w.muted("Shown because AUTH_DEV_MODE=true in .env. Turn it off for the demo.", 12),
                self.dev_name,
                self.dev_email,
                self.dev_button,
            ]

        return ft.Container(
            expand=4,
            bgcolor=t.SURFACE,
            alignment=ft.Alignment.CENTER,
            padding=40,
            content=ft.Container(
                width=380,
                content=ft.Column(parts, spacing=12, tight=True,
                                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            ),
        )

    def build(self):
        return ft.Row([self._hero(), self._panel()], spacing=0, expand=True,
                      vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    # ---------- actions ----------
    def _set_busy(self, busy, message=""):
        self.google_button.disabled = busy
        self.dev_button.disabled = busy
        self.status.visible = busy
        self.status.content = ft.Row(
            [ft.ProgressRing(width=18, height=18, stroke_width=2, color=t.PRIMARY), w.muted(message)],
            spacing=10) if busy else None
        if busy:
            self.error.visible = False
        self.page.update()

    def _show_error(self, error):
        self.error.content = w.notice(friendly_error(error), "error")
        self.error.visible = True
        self.page.update()

    async def google_sign_in(self, e=None):
        self._set_busy(True, "Finish signing in in your browser, then come back here...")
        try:
            user = await self.app.io(auth_service.login_with_google)
        except Exception as error:
            log.warning("Google sign-in failed: %s", error)
            self._set_busy(False)
            self._show_error(error)
            return
        self.app.enter(user)

    async def dev_sign_in(self, e=None):
        self._set_busy(True, "Signing in...")
        try:
            user = await self.app.io(auth_service.login_dev, self.dev_name.value, self.dev_email.value)
        except Exception as error:
            self._set_busy(False)
            self._show_error(error)
            return
        self.app.enter(user)
