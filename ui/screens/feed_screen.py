"""The feed: every found item, with live search through the hash-table index."""
from datetime import date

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
                                   self.on_category_select, width=200)
        self.location = w.dropdown([(ALL, "All places")] + LOCATIONS, ALL,
                                   self.on_filter_change, width=190)
        self.availability = ft.SegmentedButton(
            segments=[ft.Segment(value="available", label=ft.Text("Available")),
                      ft.Segment(value="all", label=ft.Text("All"))],
            selected=["available"],
            show_selected_icon=False,
            on_change=self.on_filter_change,
            style=ft.ButtonStyle(
                bgcolor={ft.ControlState.SELECTED: t.PRIMARY_SOFT, ft.ControlState.DEFAULT: t.SURFACE},
                color={ft.ControlState.SELECTED: t.PRIMARY_DARK, ft.ControlState.DEFAULT: t.MUTED},
                side=ft.BorderSide(1, t.BORDER),
                shape=ft.RoundedRectangleBorder(radius=t.RADIUS_SMALL),
                text_style=ft.TextStyle(size=13, weight=t.SEMI),
            ),
        )
        self.chips = {}
        self.chip_row = ft.Row(spacing=8, scroll=ft.ScrollMode.HIDDEN)
        self.summary = w.text("", 14, t.SEMI)
        self.index_note = w.info_chip(ft.Icons.MEMORY, "hash index ready")
        self.stats_row = ft.Row(spacing=14)
        self.body = ft.Container(w.loading("Loading the feed..."), expand=True)

    def _chip(self, key, label, icon=None):
        selected = key == (self.category.value or ALL)
        fg = t.PRIMARY_DARK if selected else t.MUTED
        parts = []
        if icon:
            parts.append(ft.Icon(icon, size=15, color=fg))
        parts.append(w.text(label, 12, t.SEMI, fg))
        chip = ft.Container(
            content=ft.Row(parts, spacing=6, tight=True),
            bgcolor=t.PRIMARY_SOFT if selected else t.SURFACE,
            border=ft.Border.all(1, t.PRIMARY if selected else t.BORDER),
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=12, vertical=7),
            ink=True,
            animate=t.hover_animation(),
            on_click=lambda e, k=key: self.pick_category(k),
        )
        self.chips[key] = chip
        return chip

    def _build_chips(self):
        self.chip_row.controls = [self._chip(ALL, "Everything", ft.Icons.APPS)] + [
            self._chip(category, category, t.category_style(category)[0]) for category in CATEGORIES]

    def _refresh_chips(self):
        active = self.category.value or ALL
        for key, chip in self.chips.items():
            selected = key == active
            fg = t.PRIMARY_DARK if selected else t.MUTED
            chip.bgcolor = t.PRIMARY_SOFT if selected else t.SURFACE
            chip.border = ft.Border.all(1, t.PRIMARY if selected else t.BORDER)
            for part in chip.content.controls:
                part.color = fg

    def build(self):
        header = w.page_header(
            "Found around the city",
            f"Hi {self.user.first_name}, lost something? Check here first.",
            w.primary_button("Post a found item", ft.Icons.ADD,
                             on_click=lambda e: self.app.navigate("post")),
        )
        self._build_chips()
        filters = w.card(
            ft.Column(
                [
                    ft.Row(
                        [self.search_box, self.category, self.location, self.availability,
                         ft.IconButton(icon=ft.Icons.REFRESH, icon_color=t.MUTED,
                                       tooltip="Reload from the database", on_click=self.reload)],
                        spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    self.chip_row,
                ],
                spacing=12, tight=True),
            padding=ft.Padding.symmetric(horizontal=14, vertical=14),
        )
        info = ft.Row([self.summary, ft.Container(expand=True), self.index_note],
                      vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return ft.Column([header, self.stats_row, filters, info, self.body], spacing=16, expand=True)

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

    def on_category_select(self, e=None):
        self._refresh_chips()
        self.on_filter_change()

    def pick_category(self, key):
        self.category.value = key
        self._refresh_chips()
        self.on_filter_change()
        self.page.update()

    def _update_stats(self):
        everything, _ = feed_service.search("", "", "", only_available=False)
        available = sum(1 for item in everything if item.status == "available")
        returned = sum(1 for item in everything if item.status == "returned")
        today = sum(1 for item in everything
                    if item.created_at and item.created_at.date() == date.today())
        self.stats_row.controls = [
            w.stat_tile(available, "items waiting for their owner", ft.Icons.INVENTORY_2_OUTLINED,
                        t.PRIMARY_SOFT, t.PRIMARY),
            w.stat_tile(returned, "already returned", ft.Icons.VERIFIED_OUTLINED,
                        t.SUCCESS_SOFT, t.SUCCESS),
            w.stat_tile(today, "posted today", ft.Icons.TODAY_OUTLINED, t.ACCENT_SOFT, t.ACCENT),
        ]

    def show_results(self):
        category = "" if self.category.value in (None, ALL) else self.category.value
        location = "" if self.location.value in (None, ALL) else self.location.value
        only_available = "available" in (self.availability.selected or [])
        query = self.search_box.value or ""

        items, info = feed_service.search(query, category, location, only_available)
        self._update_stats()

        filtered = bool(query.strip() or category or location)
        count = len(items)
        self.summary.value = (
            f"{count} matching item{'s' if count != 1 else ''}" if filtered
            else f"{count} item{'s' if count != 1 else ''} in the feed")
        if count > MAX_CARDS:
            self.summary.value += f"  (showing the newest {MAX_CARDS})"
        self.index_note.content.controls[1].value = (
            f"hash index: {info['lookups']} lookup{'s' if info['lookups'] != 1 else ''} "
            f"over {info['total_items']} items in {info['milliseconds']} ms")

        if items:
            self.body.content = item_grid([item_card(self.app, item) for item in items[:MAX_CARDS]])
        elif filtered:
            self.body.content = w.empty_state(
                ft.Icons.SEARCH_OFF, "Nothing matches yet",
                "Try another word or clear the filters. You can also create a lost alert "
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
