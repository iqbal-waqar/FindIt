"""Form to post a found item: photo, details, where it was found, contact."""
import os
from datetime import date

import flet as ft

from config.constants import CATEGORIES, LOCATIONS
from services import post_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, safe
from utils import image_utils
from utils.validators import ValidationError, validate_image_path


def _preview_bytes(path):
    with open(path, "rb") as file:
        return image_utils.make_thumbnail(file.read(), 900)


class PostItemScreen(Screen):
    nav_key = "post"

    def __init__(self, app):
        super().__init__(app)
        self.image_path = None
        self.preview_bytes = None
        self.title = w.text_field("e.g. Black leather wallet", max_length=120)
        self.category = w.dropdown(CATEGORIES, fill=True)
        self.location = w.dropdown(LOCATIONS, fill=True)
        self.location_detail = w.text_field("e.g. Platform 2, Cantt Station", max_length=160)
        self.date_found = w.text_field("YYYY-MM-DD", value=date.today().isoformat())
        self.description = w.text_field(
            "Colour, brand, anything that helps the owner recognise it. "
            "Leave out one detail so you can ask the owner to prove it is theirs.",
            multiline=True, min_lines=4, max_lines=6)
        self.contact = w.text_field("Phone / WhatsApp number or email",
                                    value=self.user.phone or self.user.email)
        self.preview = ft.Container(height=250, border_radius=t.RADIUS_SMALL + 4,
                                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS)
        self.photo_name = w.muted("", 12)
        self.remove_photo = w.link_button("Remove photo", ft.Icons.CLOSE, self.clear_photo, t.DANGER)
        self.remove_photo.visible = False
        self.submit = w.primary_button("Post to the feed", ft.Icons.PUBLISH, on_click=self.post)
        self._render_preview()

    # ---------- layout ----------
    def _render_preview(self):
        if self.image_path:
            self.preview.content = ft.Image(src=self.preview_bytes, fit=ft.BoxFit.COVER)
            self.preview.bgcolor = t.SURFACE_ALT
            self.preview.border = None
            self.preview.alignment = None
            self.photo_name.value = os.path.basename(self.image_path)
        else:
            self.preview.content = ft.Column(
                [ft.Icon(ft.Icons.ADD_A_PHOTO_OUTLINED, size=34, color=t.PRIMARY),
                 w.text("Add a photo of the item", 14, t.SEMI),
                 w.muted("JPG, PNG or WEBP", 12)],
                spacing=6, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            self.preview.bgcolor = t.PRIMARY_SOFT
            self.preview.border = ft.Border.all(1, "#BFE0DA")
            self.preview.alignment = ft.Alignment.CENTER
            self.photo_name.value = "A clear photo makes it much easier to recognise."
        self.remove_photo.visible = bool(self.image_path)

    def build(self):
        header = w.page_header(
            "Post a found item",
            "Add what you found and where, so its owner can spot it in the feed.")

        form = w.card(
            ft.Column(
                [
                    w.labeled("What did you find?", self.title),
                    ft.Row([ft.Container(w.labeled("Category", self.category), expand=True),
                            ft.Container(w.labeled("Found at", self.location), expand=True)],
                           spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
                    ft.Row([ft.Container(w.labeled("Exact spot (area, street, shop)", self.location_detail), expand=2),
                            ft.Container(w.labeled("Date found", self.date_found), expand=1)],
                           spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
                    w.labeled("Description", self.description),
                    w.labeled("How can the owner contact you?", self.contact,
                              "Shown to signed-in users on the item page."),
                    ft.Row([ft.Container(expand=True),
                            w.outline_button("Cancel", on_click=lambda e: self.app.navigate("feed")),
                            self.submit], spacing=12),
                ],
                spacing=18, tight=True),
            expand=3,
        )

        photo = w.card(
            ft.Column(
                [
                    w.subheading("Photo"),
                    self.preview,
                    self.photo_name,
                    ft.Row([w.soft_button("Choose photo", ft.Icons.IMAGE_OUTLINED, on_click=self.pick_photo),
                            self.remove_photo], spacing=8),
                    w.divider(),
                    w.subheading("Tips"),
                    w.icon_line(ft.Icons.CHECK, "Say exactly where you found it"),
                    w.icon_line(ft.Icons.CHECK, "Keep one detail secret to verify the owner"),
                    w.icon_line(ft.Icons.CHECK, "Mark it returned after the hand-over"),
                ],
                spacing=12, tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            expand=2,
        )

        return ft.Column(
            [header,
             ft.Row([form, photo], spacing=20, vertical_alignment=ft.CrossAxisAlignment.START),
             ft.Container(height=20)],
            spacing=18, expand=True, scroll=ft.ScrollMode.AUTO)

    # ---------- actions ----------
    @safe
    async def pick_photo(self, e=None):
        files = await ft.FilePicker().pick_files(
            dialog_title="Choose a photo of the item",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=False,
        )
        if not files:
            return
        path = files[0].path
        validate_image_path(path)
        try:
            self.preview_bytes = await self.app.io(_preview_bytes, path)
        except Exception:
            raise ValidationError("That file could not be read as an image.")
        self.image_path = path
        self._render_preview()
        self.page.update()

    async def clear_photo(self, e=None):
        self.image_path = None
        self.preview_bytes = None
        self._render_preview()
        self.page.update()

    @safe
    async def post(self, e=None):
        self.submit.disabled = True
        self.submit.content = "Posting..."
        self.page.update()
        try:
            item = await self.app.io(
                post_service.create_found_item,
                self.user, self.title.value, self.category.value or "", self.location.value or "",
                self.location_detail.value, self.date_found.value, self.description.value,
                self.contact.value, self.image_path,
            )
        finally:
            self.submit.disabled = False
            self.submit.content = "Post to the feed"
            self.page.update()
        self.app.toast("Posted! Thanks for helping out.", "success")
        self.app.navigate("item", item_id=item.item_id)
