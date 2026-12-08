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
        self.summary = w.muted("")
        self.body = ft.Container(w.loading("Loading your posts..."), expand=True)

    def build(self):
        header = w.page_header(
            "My posts", "Items you found. Open one to review claims and mark it returned.",
            w.primary_button("Post a found item", ft.Icons.ADD,
                             on_click=lambda e: self.app.navigate("post")))
        return ft.Column([header, self.summary, self.body], spacing=14, expand=True)

    async def load(self):
        items = await self.app.io(post_service.my_posts, self.user)
        if not items:
            self.summary.value = ""
            self.body.content = w.empty_state(
                ft.Icons.INVENTORY_2_OUTLINED, "You have not posted anything yet",
                "When you find something, post it here so its owner can get it back.",
                w.primary_button("Post a found item", ft.Icons.ADD,
                                 on_click=lambda e: self.app.navigate("post")))
        else:
            waiting = sum(item.pending_claims for item in items)
            returned = sum(1 for item in items if item.status == "returned")
            self.summary.value = (f"{len(items)} post{'s' if len(items) != 1 else ''}  -  "
                                  f"{waiting} claim{'s' if waiting != 1 else ''} waiting  -  "
                                  f"{returned} returned")
            cards = []
            for item in items:
                footer = None
                if item.pending_claims and item.status == "available":
                    footer = w.pill(
                        f"{item.pending_claims} claim{'s' if item.pending_claims != 1 else ''} waiting",
                        t.ACCENT_SOFT, t.ACCENT, ft.Icons.FRONT_HAND_OUTLINED)
                    footer = ft.Row([footer])
                cards.append(item_card(self.app, item, footer, back="my_posts"))
            grid = item_grid(cards)
            grid.child_aspect_ratio = 0.76
            self.body.content = grid
        self.page.update()
