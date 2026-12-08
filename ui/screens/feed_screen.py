"""The feed: every found item, with live search through the hash-table index."""
import flet as ft

from config.constants import CATEGORIES, LOCATIONS
from services import feed_service, index_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, safe
from ui.components.item_card import item_card, item_grid

ALL = "all"
MAX_CARDS = 60


class FeedScreen(Screen):
    nav_key = "feed"

    def __init__(self, app):
        super().__init__(app)
        self.search_box = w.text_field(
            "Search: wallet, charger, ID card, keys...",
            prefix_icon=ft.Icons.SEARCH, on_change=self.on_filter_change, expand=True)
        self.category = w.dropdown([(ALL, "All categories")] + CATEGORIES, ALL,
                                   self.on_filter_change, width=200)
        self.location = w.dropdown([(ALL, "All places")] + LOCATIONS, ALL,
                                   self.on_filter_change, width=190)
        self.availability = ft.SegmentedButton(
            segments=[ft.Segment(value="available", label=ft.Text("Available")),
                      ft.Segment(value="all", label=ft.Text("All"))],
            selected=["available"],
            show_selected_icon=False,
            on_change=self.on_filter_change,
        )
        self.summary = w.muted("")
        self.index_note = w.text("", 12, color=t.FAINT)
        self.body = ft.Container(w.loading("Loading the feed..."), expand=True)

    def build(self):
        header = w.page_header(
            "Found around the city",
            f"Hi {self.user.first_name}, lost something? Check here first.",
            w.primary_button("Post a found item", ft.Icons.ADD,
                             on_click=lambda e: self.app.navigate("post")),
        )
        filters = w.card(
            ft.Row(
                [self.search_box, self.category, self.location, self.availability,
                 ft.IconButton(icon=ft.Icons.REFRESH, icon_color=t.MUTED,
                               tooltip="Reload from the database", on_click=self.reload)],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=14,
        )
        info = ft.Row([self.summary, ft.Container(expand=True), self.index_note])
        return ft.Column([header, filters, info, self.body], spacing=16, expand=True)

    # ---------- data ----------
    async def load(self):
        await self.app.io(feed_service.refresh)
        self.show_results()

    @safe
    async def reload(self, e=None):
        self.body.content = w.loading("Refreshing...")
        self.page.update()
        await self.app.io(feed_service.refresh)
        self.show_results()
        self.app.toast("Feed is up to date", "success")

    def on_filter_change(self, e=None):
        if index_service.index.loaded:
            self.show_results()

    def show_results(self):
        category = "" if self.category.value in (None, ALL) else self.category.value
        location = "" if self.location.value in (None, ALL) else self.location.value
        only_available = "available" in (self.availability.selected or [])
        query = self.search_box.value or ""

        items, info = feed_service.search(query, category, location, only_available)

        filtered = bool(query.strip() or category or location)
        count = len(items)
        self.summary.value = (
            f"{count} matching item{'s' if count != 1 else ''}" if filtered
            else f"{count} item{'s' if count != 1 else ''} in the feed")
        if count > MAX_CARDS:
            self.summary.value += f"  (showing the newest {MAX_CARDS})"
        self.index_note.value = (
            f"hash index: {info['lookups']} lookup{'s' if info['lookups'] != 1 else ''} "
            f"over {info['total_items']} items in {info['milliseconds']} ms")

        if items:
            self.body.content = item_grid([item_card(self.app, item) for item in items[:MAX_CARDS]])
        elif filtered:
            self.body.content = w.empty_state(
                ft.Icons.SEARCH_OFF, "Nothing matches yet",
                "Try another word or clear the filters. You can also create a lost alert\n"
                "and FindIt will tell you when a matching item is posted.",
                w.soft_button("Create a lost alert", ft.Icons.NOTIFICATIONS_NONE,
                              on_click=lambda e: self.app.navigate("alerts")))
        else:
            self.body.content = w.empty_state(
                ft.Icons.INBOX_OUTLINED, "The feed is empty",
                "Found something? Be the first to report it.",
                w.primary_button("Post a found item", ft.Icons.ADD,
                                 on_click=lambda e: self.app.navigate("post")))
        self.page.update()
