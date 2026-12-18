"""Items the signed-in user has posted, with waiting claims highlighted."""
import flet as ft

from services import post_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen
from ui.components.item_card import item_card, item_grid


class MyPostsScreen(Screen):
    nav_key = "my_posts"

    def __init__(self, app):
        super().__init__(app)
        self.stats_row = ft.Row(spacing=14, visible=False)
        self.body = ft.Container(w.loading("Loading your posts..."), expand=True)

    def build(self):
        header = w.page_header(
            "My posts", "Items you found. Open one to review claims and mark it returned.",
            w.primary_button("Post a found item", ft.Icons.ADD,
                             on_click=lambda e: self.app.navigate("post")))
        return ft.Column([header, self.stats_row, self.body], spacing=16, expand=True)

    async def load(self):
        items = await self.app.io(post_service.my_posts, self.user)
        if not items:
            self.stats_row.visible = False
            self.body.content = w.empty_state(
                ft.Icons.INVENTORY_2_OUTLINED, "You have not posted anything yet",
                "Found a wallet, phone or keys somewhere in the city? Post it here with a photo "
                "and FindIt will show it to people who are looking for it.",
                w.primary_button("Post a found item", ft.Icons.ADD,
                                 on_click=lambda e: self.app.navigate("post")))
        else:
            waiting = sum(item.pending_claims for item in items if item.status == "available")
            returned = sum(1 for item in items if item.status == "returned")
            available = sum(1 for item in items if item.status == "available")
            self.stats_row.controls = [
                w.stat_tile(len(items), "items you posted", ft.Icons.INVENTORY_2_OUTLINED,
                            t.PRIMARY_SOFT, t.PRIMARY),
                w.stat_tile(available, "still waiting for the owner", ft.Icons.HOURGLASS_EMPTY,
                            t.INFO_SOFT, t.INFO),
                w.stat_tile(waiting, "claims to review", ft.Icons.FRONT_HAND_OUTLINED,
                            t.ACCENT_SOFT, t.ACCENT),
                w.stat_tile(returned, "returned to owners", ft.Icons.VERIFIED_OUTLINED,
                            t.SUCCESS_SOFT, t.SUCCESS),
            ]
            self.stats_row.visible = True
            cards = []
            for item in items:
                footer = None
                if item.pending_claims and item.status == "available":
                    footer = ft.Row([w.pill(
                        f"{item.pending_claims} claim{'s' if item.pending_claims != 1 else ''} waiting",
                        t.ACCENT_SOFT, t.ACCENT, ft.Icons.FRONT_HAND_OUTLINED)])
                cards.append(item_card(self.app, item, footer, back="my_posts"))
            grid = item_grid(cards)
            grid.child_aspect_ratio = 0.76
            self.body.content = grid
        self.page.update()
