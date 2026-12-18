"""Lost alerts: say what you lost and get matched with found items (queue + hash index)."""
import flet as ft

from config.constants import CATEGORIES, LOCATIONS
from services import alert_service, match_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, safe
from utils.time_utils import time_ago

ANYWHERE = "anywhere"


class LostAlertsScreen(Screen):
    nav_key = "alerts"

    def __init__(self, app):
        super().__init__(app)
        self.title = w.text_field("e.g. Black leather wallet", max_length=120)
        self.category = w.dropdown(CATEGORIES, fill=True)
        self.location = w.dropdown([(ANYWHERE, "Not sure")] + LOCATIONS, ANYWHERE, fill=True)
        self.description = w.text_field("Colour, brand, what was inside...",
                                        multiline=True, min_lines=3, max_lines=5)
        self.submit = w.primary_button("Create alert", ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED,
                                       on_click=self.create)
        self.queue_note = w.info_chip(ft.Icons.LOW_PRIORITY, "matching queue: idle")
        self.list_title = w.text("Your alerts", 15, t.SEMI)
        self.body = ft.Container(w.loading("Loading your alerts..."), expand=True)

    def build(self):
        header = w.page_header(
            "Lost alerts",
            "Tell FindIt what you lost. New found items are matched to your alert automatically.")

        form_head = ft.Container(
            content=ft.Row(
                [ft.Container(ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED, size=22, color=t.ON_PRIMARY),
                              bgcolor=ft.Colors.with_opacity(0.18, "#FFFFFF"), width=44, height=44,
                              border_radius=14, alignment=ft.Alignment.CENTER),
                 ft.Column([w.text("I lost something", 17, t.BOLD, t.ON_PRIMARY),
                            w.text("We will keep looking for you.", 12,
                                   color=ft.Colors.with_opacity(0.8, "#FFFFFF"))], spacing=1)],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            gradient=t.brand_gradient(),
            padding=ft.Padding.symmetric(horizontal=20, vertical=18),
            border_radius=ft.BorderRadius.only(top_left=t.RADIUS, top_right=t.RADIUS),
        )
        form_body = ft.Container(
            content=ft.Column(
                [
                    w.labeled("What did you lose?", self.title),
                    w.labeled("Category", self.category),
                    w.labeled("Where do you think you lost it?", self.location),
                    w.labeled("Description", self.description),
                    ft.Row([self.submit], alignment=ft.MainAxisAlignment.END),
                ],
                spacing=16, tight=True),
            padding=22,
        )
        form = ft.Container(
            content=ft.Column([form_head, form_body], spacing=0, tight=True),
            bgcolor=t.SURFACE, border_radius=t.RADIUS, border=ft.Border.all(1, t.BORDER),
            shadow=t.soft_shadow(), clip_behavior=ft.ClipBehavior.ANTI_ALIAS, width=380,
        )
        how = w.step_strip([
            (ft.Icons.EDIT_NOTE, "Describe it", "Category, place and a few words."),
            (ft.Icons.JOIN_INNER, "We match", "Every new found item is scored against your alert."),
            (ft.Icons.FRONT_HAND_OUTLINED, "Claim it", "Open a match and press \"This is mine!\"."),
        ])
        right = ft.Column(
            [how,
             ft.Row([self.list_title, ft.Container(expand=True), self.queue_note],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER),
             self.body],
            spacing=14, expand=True)
        return ft.Column(
            [header,
             ft.Row([ft.Column([form, ft.Container(height=20)], scroll=ft.ScrollMode.AUTO, width=390),
                     right],
                    spacing=22, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH)],
            spacing=16, expand=True)

    async def load(self):
        listing = await self.app.io(alert_service.my_alerts_with_matches, self.user)
        waiting = match_service.queue_size()
        self.queue_note.content.controls[1].value = (
            f"matching queue: {waiting} request{'s' if waiting != 1 else ''} waiting" if waiting
            else "matching queue: idle")
        if not listing:
            self.list_title.value = "Your alerts"
            self.body.content = w.empty_state(
                ft.Icons.NOTIFICATIONS_NONE, "No alerts yet",
                "Create an alert on the left. When someone posts a similar found item, "
                "it will show up here with a match score.")
        else:
            active = sum(1 for alert, _ in listing if alert.status == "active")
            self.list_title.value = f"Your alerts  -  {active} active"
            self.body.content = ft.Column(
                [self._alert_card(alert, matches) for alert, matches in listing]
                + [ft.Container(height=20)],
                spacing=14, scroll=ft.ScrollMode.AUTO, expand=True)
        self.page.update()

    def _match_row(self, match):
        return ft.Container(
            content=ft.Row(
                [
                    w.photo(self.app, match.item_image_key, match.item_category, max_side=160,
                            width=56, height=56, radius=12, icon_size=24),
                    ft.Column(
                        [w.one_line(match.item_title, 14, t.SEMI),
                         w.one_line(f"Found at {match.item_location}", 12, color=t.MUTED)],
                        spacing=2, expand=True),
                    w.pill(f"{match.score}% match",
                           *((t.SUCCESS_SOFT, t.SUCCESS) if match.score >= 70
                             else (t.ACCENT_SOFT, t.ACCENT) if match.score >= 40
                             else (t.SURFACE, t.MUTED)),
                           ft.Icons.AUTO_AWESOME),
                    w.status_pill(match.item_status),
                    w.outline_button(
                        "Open", ft.Icons.ARROW_FORWARD,
                        on_click=lambda e: self.app.navigate("item", item_id=match.item_id, back="alerts")),
                ],
                spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=t.SURFACE_ALT, border=ft.Border.all(1, t.BORDER),
            border_radius=t.RADIUS_SMALL + 4, padding=10,
        )

    def _alert_card(self, alert, matches):
        active = alert.status == "active"
        pills = [w.category_pill(alert.category)]
        if alert.location_lost:
            pills.append(w.pill(alert.location_lost, t.SURFACE_ALT, t.MUTED, ft.Icons.PLACE_OUTLINED))
        pills.append(w.pill("Active", t.SUCCESS_SOFT, t.SUCCESS) if active
                     else w.pill("Closed", t.SURFACE_ALT, t.MUTED))

        async def close(e):
            await self._close(alert)

        icon, icon_bg, icon_fg = t.category_style(alert.category)
        head = ft.Row(
            [ft.Container(ft.Icon(icon, size=22, color=icon_fg), bgcolor=icon_bg, width=46, height=46,
                          border_radius=14, alignment=ft.Alignment.CENTER),
             ft.Column([w.text(alert.title, 16, t.SEMI),
                        w.text(f"Created {time_ago(alert.created_at)}", 12, color=t.FAINT)],
                       spacing=1, expand=True)]
            + ([w.link_button("Found it - close alert", ft.Icons.CHECK, close, t.MUTED)] if active else []),
            spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER)

        parts = [head, ft.Row(pills, spacing=8, wrap=True)]
        if alert.description:
            parts.append(w.muted(alert.description, 13))
        if matches:
            parts.append(w.text(f"{len(matches)} possible match{'es' if len(matches) != 1 else ''}",
                                13, t.SEMI, t.PRIMARY_DARK))
            parts += [self._match_row(match) for match in matches]
        elif active:
            parts.append(w.notice("No matching item yet. You will see it here as soon as one is posted.",
                                  "warning"))
        return w.card(ft.Column(parts, spacing=12, tight=True,
                                horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    @safe
    async def create(self, e=None):
        location = "" if self.location.value in (None, ANYWHERE) else self.location.value
        self.submit.disabled = True
        self.page.update()
        try:
            _, new_matches = await self.app.io(
                alert_service.create_alert, self.user, self.title.value,
                self.category.value or "", location, self.description.value)
        finally:
            self.submit.disabled = False
            self.page.update()
        self.title.value = ""
        self.description.value = ""
        if new_matches:
            self.app.toast(f"Alert created - {new_matches} possible match"
                           f"{'es' if new_matches != 1 else ''} found already!", "success")
        else:
            self.app.toast("Alert created. We will match new found items against it.", "success")
        await self.load()

    @safe
    async def _close(self, alert):
        await self.app.io(alert_service.close_alert, self.user, alert)
        self.app.toast("Alert closed")
        await self.load()
        await self.app.refresh_badges()
