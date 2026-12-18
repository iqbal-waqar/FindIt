"""Claims the signed-in user has sent."""
import flet as ft

from services import claim_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen
from utils.time_utils import time_ago


class MyClaimsScreen(Screen):
    nav_key = "my_claims"

    def __init__(self, app):
        super().__init__(app)
        self.stats_row = ft.Row(spacing=14, visible=False)
        self.body = ft.Container(w.loading("Loading your claims..."), expand=True)

    def build(self):
        header = w.page_header("My claims", "Items you said are yours, and what the finder decided.")
        return ft.Column([header, self.stats_row, self.body], spacing=16, expand=True)

    def _row(self, claim):
        accent = {"pending": t.ACCENT, "accepted": t.SUCCESS, "rejected": t.DANGER}.get(claim.status, t.INFO)

        def open_item(e):
            self.app.navigate("item", item_id=claim.item_id, back="my_claims")

        row = ft.Container(
            content=ft.Row(
                [
                    ft.Container(width=4, height=56, bgcolor=accent, border_radius=2),
                    w.photo(self.app, claim.item_image_key, claim.item_category, max_side=200,
                            width=64, height=64, radius=14, icon_size=26),
                    ft.Column(
                        [w.one_line(claim.item_title, 15, t.SEMI),
                         w.icon_line(ft.Icons.PLACE_OUTLINED, claim.item_location or "Location not given", 12),
                         ft.Row([ft.Icon(ft.Icons.FORMAT_QUOTE, size=14, color=t.FAINT),
                                 ft.Container(w.one_line(claim.proof_message, 13, color=t.MUTED), expand=True)],
                                spacing=4)],
                        spacing=3, expand=True),
                    ft.Column(
                        [w.claim_pill(claim.status),
                         w.text(f"sent {time_ago(claim.created_at)}", 12, color=t.FAINT)],
                        spacing=6, horizontal_alignment=ft.CrossAxisAlignment.END),
                    ft.Container(ft.Icon(ft.Icons.CHEVRON_RIGHT, size=22, color=t.FAINT), padding=4),
                ],
                spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.Padding.only(left=14, right=10, top=12, bottom=12),
            bgcolor=t.SURFACE, border_radius=t.RADIUS, border=ft.Border.all(1, t.BORDER),
            shadow=t.soft_shadow(), ink=True, on_click=open_item, animate=t.hover_animation(),
        )

        def on_hover(e):
            hovering = e.data in (True, "true")
            row.border = ft.Border.all(1, t.PRIMARY_SOFT if hovering else t.BORDER)
            row.shadow = t.lifted_shadow() if hovering else t.soft_shadow()
            row.update()

        row.on_hover = on_hover
        return row

    async def load(self):
        claims = await self.app.io(claim_service.my_claims, self.user)
        if not claims:
            self.stats_row.visible = False
            self.body.content = w.empty_state(
                ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED, "No claims yet",
                "See something of yours in the feed? Open it, press \"This is mine!\" and tell the "
                "finder a detail only the owner would know.",
                w.primary_button("Browse the feed", ft.Icons.DYNAMIC_FEED_OUTLINED,
                                 on_click=lambda e: self.app.navigate("feed")))
        else:
            pending = sum(1 for c in claims if c.status == "pending")
            accepted = sum(1 for c in claims if c.status == "accepted")
            rejected = sum(1 for c in claims if c.status == "rejected")
            self.stats_row.controls = [
                w.stat_tile(pending, "waiting for the finder", ft.Icons.HOURGLASS_EMPTY,
                            t.ACCENT_SOFT, t.ACCENT),
                w.stat_tile(accepted, "accepted", ft.Icons.CHECK_CIRCLE_OUTLINE,
                            t.SUCCESS_SOFT, t.SUCCESS),
                w.stat_tile(rejected, "not accepted", ft.Icons.HIGHLIGHT_OFF,
                            t.DANGER_SOFT, t.DANGER),
            ]
            self.stats_row.visible = True
            self.body.content = ft.Column(
                [self._row(claim) for claim in claims] + [ft.Container(height=20)],
                spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
        self.page.update()
