"""Sign-in screen: Google (through Firebase) and an optional developer sign-in."""
import flet as ft

from config.constants import APP_NAME, APP_TAGLINE
from config.settings import settings
from services import auth_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, friendly_error, log

_HERO_TEXT = "#FFFFFF"
_HERO_MUTED = ft.Colors.with_opacity(0.78, "#FFFFFF")
_GLASS = ft.Colors.with_opacity(0.10, "#FFFFFF")
_GLASS_BORDER = ft.Colors.with_opacity(0.18, "#FFFFFF")


class LoginScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.error = ft.Container(visible=False)
        self.status = ft.Container(visible=False)
        self.google_button = None
        self.dev_name = w.text_field("Your name", prefix_icon=ft.Icons.PERSON_OUTLINE)
        self.dev_email = w.text_field("you@example.com", prefix_icon=ft.Icons.MAIL_OUTLINE,
                                      on_submit=self.dev_sign_in)
        self.dev_button = w.soft_button("Continue", ft.Icons.ARROW_FORWARD, on_click=self.dev_sign_in)

    def _feature(self, icon, title, subtitle):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(ft.Icon(icon, size=22, color=_HERO_TEXT),
                                 bgcolor=ft.Colors.with_opacity(0.16, "#FFFFFF"),
                                 width=46, height=46, border_radius=14, alignment=ft.Alignment.CENTER),
                    ft.Column([w.text(title, 15, t.SEMI, _HERO_TEXT),
                               w.text(subtitle, 13, color=_HERO_MUTED)],
                              spacing=2, expand=True),
                ],
                spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=_GLASS,
            border=ft.Border.all(1, _GLASS_BORDER),
            border_radius=16,
            padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        )

    def _chip(self, icon, label):
        return ft.Container(
            content=ft.Row([ft.Icon(icon, size=14, color=t.ACCENT_BRIGHT),
                            w.text(label, 12, t.MEDIUM, _HERO_TEXT)], spacing=6, tight=True),
            bgcolor=ft.Colors.with_opacity(0.12, "#000000"),
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        )

    def _hero(self):
        city = settings.city_name or "the city"
        content = ft.Column(
            [
                ft.Row([w.logo_mark(46),
                        ft.Column([w.text(APP_NAME, 22, t.BOLD, _HERO_TEXT),
                                   w.text(APP_TAGLINE, 12, color=_HERO_MUTED)], spacing=0)],
                       spacing=12),
                ft.Container(expand=True),
                w.text(f"Lost something in {city}?", 40, t.BOLD, _HERO_TEXT),
                w.text("Someone probably found it.", 40, t.BOLD, t.ACCENT_BRIGHT),
                ft.Container(height=12),
                w.text("People report what they lose and what they find. FindIt matches the "
                       "reports by category, place and keywords so items get back to their owners.",
                       16, color=_HERO_MUTED),
                ft.Container(height=28),
                self._feature(ft.Icons.ADD_A_PHOTO_OUTLINED, "Found something?",
                              "Post a photo, where you found it and how to reach you."),
                ft.Container(height=10),
                self._feature(ft.Icons.SEARCH, "Lost something?",
                              "Search the feed, or report it and get matched automatically."),
                ft.Container(height=10),
                self._feature(ft.Icons.FRONT_HAND_OUTLINED, "This is mine!",
                              "Send a claim with proof and collect your item."),
                ft.Container(expand=True),
                ft.Row([self._chip(ft.Icons.GRID_ON, "Hash-table search"),
                        self._chip(ft.Icons.LOW_PRIORITY, "FIFO claim queue"),
                        self._chip(ft.Icons.LINEAR_SCALE, "Linked-list history")],
                       spacing=8, wrap=True),
            ],
            spacing=0,
        )
        decor = [
            ft.Container(width=420, height=420, border_radius=210, right=-160, top=-160,
                         bgcolor=ft.Colors.with_opacity(0.07, "#FFFFFF")),
            ft.Container(width=300, height=300, border_radius=150, left=-120, bottom=-120,
                         bgcolor=ft.Colors.with_opacity(0.06, "#FFFFFF")),
            ft.Container(width=140, height=140, border_radius=70, right=120, bottom=140,
                         bgcolor=ft.Colors.with_opacity(0.10, t.ACCENT_BRIGHT)),
        ]
        return ft.Container(
            expand=5,
            gradient=t.brand_gradient(),
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Stack(
                decor + [ft.Container(content, padding=ft.Padding.symmetric(horizontal=60, vertical=48),
                                      expand=True)],
                expand=True),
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
            height=52,
            on_click=self.google_sign_in,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.DEFAULT: t.SURFACE, ft.ControlState.HOVERED: t.SURFACE_ALT},
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=14),
                side=ft.BorderSide(width=1.5, color=t.BORDER),
            ),
        )
        return self.google_button

    def _dev_form(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row([ft.Icon(ft.Icons.CODE, size=16, color=t.MUTED),
                            w.text("Developer sign-in", 13, t.SEMI, t.MUTED)], spacing=6),
                    w.muted("Shown because AUTH_DEV_MODE=true in .env. Turn it off for the demo.", 12),
                    self.dev_name,
                    self.dev_email,
                    self.dev_button,
                ],
                spacing=10, tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            bgcolor=t.SURFACE_ALT,
            border=ft.Border.all(1, t.BORDER),
            border_radius=16,
            padding=16,
        )

    def _panel(self):
        parts = [
            ft.Container(w.logo_full(210), alignment=ft.Alignment.CENTER),
            ft.Container(height=4),
            w.text("Welcome", 28, t.BOLD, text_align=ft.TextAlign.CENTER),
            w.muted("Sign in to see what has been found around the city.", 14,
                    text_align=ft.TextAlign.CENTER),
            ft.Container(height=14),
            self._google_button(),
        ]
        if settings.allowed_email_domain:
            parts.append(w.muted(f"Use your @{settings.allowed_email_domain} account.", 12,
                                 text_align=ft.TextAlign.CENTER))
        if not settings.google_login_configured:
            parts.append(w.notice(
                "Google sign-in is not set up yet. Add FIREBASE_WEB_API_KEY to .env and the "
                "OAuth client file to credentials/ (see docs/firebase_setup.md).", "warning"))
        parts += [self.status, self.error]

        if settings.auth_dev_mode:
            parts += [
                ft.Container(height=6),
                ft.Row([ft.Container(w.divider(), expand=True), w.muted("or", 12),
                        ft.Container(w.divider(), expand=True)], spacing=12),
                ft.Container(height=2),
                self._dev_form(),
            ]
        parts += [ft.Container(height=10),
                  w.text("By signing in you agree to share your name and email with other users "
                         "when you post or claim an item.", 11, color=t.FAINT,
                         text_align=ft.TextAlign.CENTER)]

        return ft.Container(
            expand=4,
            bgcolor=t.SURFACE,
            alignment=ft.Alignment.CENTER,
            padding=40,
            content=ft.Container(
                width=380,
                content=ft.Column(parts, spacing=12, tight=True, scroll=ft.ScrollMode.AUTO,
                                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            ),
        )

    def build(self):
        return ft.Row([self._hero(), self._panel()], spacing=0, expand=True,
                      vertical_alignment=ft.CrossAxisAlignment.STRETCH)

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
