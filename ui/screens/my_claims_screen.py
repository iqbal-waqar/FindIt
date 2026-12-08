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
        self.body = ft.Container(w.loading("Loading your claims..."), expand=True)

    def build(self):
        header = w.page_header("My claims", "Items you said are yours, and what the finder decided.")
        return ft.Column([header, self.body], spacing=16, expand=True)

    def _row(self, claim):
        return w.card(
            ft.Row(
                [
                    ft.Container(ft.Icon(ft.Icons.FRONT_HAND_OUTLINED, size=20, color=t.PRIMARY),
                                 bgcolor=t.PRIMARY_SOFT, width=44, height=44, border_radius=12,
                                 alignment=ft.Alignment.CENTER),
                    ft.Column(
                        [w.one_line(claim.item_title, 15, t.SEMI),
                         w.one_line(f"\"{claim.proof_message}\"", 13, color=t.MUTED)],
                        spacing=2, expand=True),
                    w.text(time_ago(claim.created_at), 12, color=t.FAINT),
                    w.claim_pill(claim.status),
                    w.outline_button(
                        "Open", ft.Icons.ARROW_FORWARD,
                        on_click=lambda e: self.app.navigate("item", item_id=claim.item_id, back="my_claims")),
                ],
                spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=16,
        )

    async def load(self):
        claims = await self.app.io(claim_service.my_claims, self.user)
        if not claims:
            self.body.content = w.empty_state(
                ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED, "No claims yet",
                "See something of yours in the feed? Open it and press \"This is mine!\".",
                w.primary_button("Browse the feed", on_click=lambda e: self.app.navigate("feed")))
        else:
            self.body.content = ft.Column(
                [self._row(claim) for claim in claims] + [ft.Container(height=20)],
                spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
        self.page.update()
