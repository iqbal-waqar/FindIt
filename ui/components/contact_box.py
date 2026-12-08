"""Shows how to reach a person, with Copy / WhatsApp / Email shortcuts."""
import flet as ft

from ui import theme as t
from ui import widgets as w
from utils.validators import phone_digits


def contact_box(app, title, name, contact, email=""):
    """contact: free text typed by the finder (phone number or email)."""
    async def copy(e):
        await ft.Clipboard().set(contact)
        app.toast("Contact copied", "success")

    async def open_url(url):
        await ft.UrlLauncher().launch_url(url)

    buttons = [w.outline_button("Copy", ft.Icons.CONTENT_COPY, on_click=copy)]

    digits = phone_digits(contact)
    if digits:
        async def whatsapp(e):
            await open_url(f"https://wa.me/{digits}")
        buttons.append(w.soft_button("WhatsApp", ft.Icons.CHAT_OUTLINED, on_click=whatsapp))

    address = contact.strip() if "@" in contact and " " not in contact.strip() else email
    if address:
        async def send_email(e):
            await open_url(f"mailto:{address}")
        buttons.append(w.outline_button("Email", ft.Icons.MAIL_OUTLINE, on_click=send_email))

    return ft.Container(
        content=ft.Column(
            [
                w.text(title, 12, t.SEMI, t.MUTED),
                ft.Row(
                    [w.avatar(name, 20),
                     ft.Column([w.text(name, 14, t.SEMI),
                                w.text(contact, 15, t.SEMI, t.PRIMARY_DARK, selectable=True)],
                               spacing=1, expand=True)],
                    spacing=12),
                ft.Row(buttons, spacing=10, wrap=True),
            ],
            spacing=12, tight=True),
        bgcolor=t.SURFACE_ALT,
        border=ft.Border.all(1, t.BORDER),
        border_radius=t.RADIUS_SMALL + 4,
        padding=16,
    )
