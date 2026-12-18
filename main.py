"""FindIt - Smart Lost & Found System.

Run with:   python main.py
"""
import flet as ft

from ui.app import FindItApp


async def main(page: ft.Page):
    app = FindItApp(page)
    await app.start()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
