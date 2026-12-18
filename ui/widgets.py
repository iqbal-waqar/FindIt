"""Small reusable building blocks so every screen looks consistent.

All Flet styling lives here; screens only compose these helpers.
"""
import asyncio
from functools import lru_cache

import flet as ft

from config.settings import BASE_DIR
from services import image_service
from ui import theme as t

LOGO_DIR = BASE_DIR / "assets" / "logo"


@lru_cache(maxsize=4)
def logo_bytes(name="findit-mark.png"):
    """PNG bytes of a logo file in assets/logo, or None if it is missing."""
    path = LOGO_DIR / name
    return path.read_bytes() if path.exists() else None


def logo_mark(size=40, radius=None):
    """The icon-only FindIt mark. Falls back to a teal icon box if the PNG is missing."""
    data = logo_bytes("findit-mark.png")
    if data:
        return ft.Image(src=data, width=size, height=size, fit=ft.BoxFit.CONTAIN)
    return ft.Container(
        ft.Icon(ft.Icons.TRAVEL_EXPLORE, size=size * 0.55, color=t.ON_PRIMARY),
        bgcolor=t.PRIMARY, width=size, height=size,
        border_radius=radius if radius is not None else size * 0.3,
        alignment=ft.Alignment.CENTER,
    )


def logo_full(width=200):
    """The square logo with the name (white background)."""
    data = logo_bytes("findit-logo.png")
    if data:
        return ft.Image(src=data, width=width, height=width, fit=ft.BoxFit.CONTAIN)
    return logo_mark(width * 0.5)


def text(value, size=14, weight=None, color=t.TEXT, **kwargs):
    return ft.Text(str(value), size=size, weight=weight, color=color, **kwargs)


def heading(value, size=26):
    return text(value, size=size, weight=t.BOLD)


def subheading(value):
    return text(value, size=16, weight=t.SEMI)


def muted(value, size=13, **kwargs):
    return text(value, size=size, color=t.MUTED, **kwargs)


def one_line(value, size=14, weight=None, color=t.TEXT):
    return text(value, size=size, weight=weight, color=color, max_lines=1,
                overflow=ft.TextOverflow.ELLIPSIS)


def page_header(title, subtitle, action=None):
    accent = ft.Container(width=34, height=4, bgcolor=t.PRIMARY, border_radius=2)
    left = ft.Column([heading(title), accent, muted(subtitle, 14)], spacing=6, expand=True)
    return ft.Row([left] + ([action] if action else []),
                  vertical_alignment=ft.CrossAxisAlignment.CENTER)


def _input_border():
    return {
        ft.ControlState.DEFAULT: ft.OutlineInputBorder(
            border_radius=t.RADIUS_SMALL, side=ft.BorderSide(width=1, color=t.BORDER)),
        ft.ControlState.FOCUSED: ft.OutlineInputBorder(
            border_radius=t.RADIUS_SMALL, side=ft.BorderSide(width=2, color=t.PRIMARY)),
    }


def text_field(hint="", value="", multiline=False, min_lines=1, max_lines=1, **kwargs):
    return ft.TextField(
        value=value,
        hint_text=hint,
        hint_style=ft.TextStyle(color=t.FAINT, size=14),
        text_size=14,
        color=t.TEXT,
        cursor_color=t.PRIMARY,
        multiline=multiline,
        min_lines=min_lines,
        max_lines=max_lines,
        filled=True,
        fill_color=t.SURFACE,
        border=_input_border(),
        content_padding=ft.Padding.symmetric(horizontal=14, vertical=14),
        **kwargs,
    )


def dropdown(options, value=None, on_select=None, width=None, fill=False):
    """options: list of strings, or (key, label) tuples. fill=True stretches to the parent width."""
    items = []
    for option in options:
        key, label = option if isinstance(option, tuple) else (option, option)
        items.append(ft.DropdownOption(key=key, text=label))
    return ft.Dropdown(
        options=items,
        value=value,
        on_select=on_select,
        width=width,
        expanded_insets=ft.Padding.all(0) if fill else None,
        text_size=14,
        color=t.TEXT,
        filled=True,
        fill_color=t.SURFACE,
        bgcolor=t.SURFACE,
        border=_input_border(),
        content_padding=ft.Padding.symmetric(horizontal=14, vertical=10),
        menu_height=320,
    )


def labeled(label, control, hint=None):
    """A small label above an input."""
    parts = [text(label, 13, t.SEMI)]
    if hint:
        parts.append(muted(hint, 12))
    return ft.Column([ft.Column(parts, spacing=1, tight=True), control], spacing=6, tight=True,
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)


def _button_style(bg, fg, hover_bg, border_color=None):
    return ft.ButtonStyle(
        bgcolor={
            ft.ControlState.DEFAULT: bg,
            ft.ControlState.HOVERED: hover_bg,
            ft.ControlState.DISABLED: t.BORDER,
        },
        color={ft.ControlState.DEFAULT: fg, ft.ControlState.DISABLED: t.FAINT},
        elevation=0,
        shape=ft.RoundedRectangleBorder(radius=12),
        side=ft.BorderSide(width=1, color=border_color) if border_color else None,
        padding=ft.Padding.symmetric(horizontal=18, vertical=0),
        text_style=ft.TextStyle(size=14, weight=t.SEMI),
    )


def primary_button(label, icon=None, on_click=None, **kwargs):
    return ft.Button(content=label, icon=icon, on_click=on_click, height=44,
                     style=_button_style(t.PRIMARY, t.ON_PRIMARY, t.PRIMARY_DARK), **kwargs)


def soft_button(label, icon=None, on_click=None, **kwargs):
    return ft.Button(content=label, icon=icon, on_click=on_click, height=44,
                     style=_button_style(t.PRIMARY_SOFT, t.PRIMARY_DARK, "#D3ECE7"), **kwargs)


def outline_button(label, icon=None, on_click=None, **kwargs):
    return ft.Button(content=label, icon=icon, on_click=on_click, height=44,
                     style=_button_style(t.SURFACE, t.TEXT, t.SURFACE_ALT, t.BORDER), **kwargs)


def danger_button(label, icon=None, on_click=None, **kwargs):
    return ft.Button(content=label, icon=icon, on_click=on_click, height=44,
                     style=_button_style(t.DANGER_SOFT, t.DANGER, "#FAD4D4"), **kwargs)


def link_button(label, icon=None, on_click=None, color=t.PRIMARY):
    return ft.TextButton(
        content=label, icon=icon, on_click=on_click,
        style=ft.ButtonStyle(color=color, text_style=ft.TextStyle(size=13, weight=t.SEMI)),
    )


def card(content, padding=22, **kwargs):
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=t.SURFACE,
        border_radius=t.RADIUS,
        border=ft.Border.all(1, t.BORDER),
        shadow=t.soft_shadow(),
        **kwargs,
    )


def pill(label, bg, fg, icon=None):
    parts = []
    if icon:
        parts.append(ft.Icon(icon, size=14, color=fg))
    parts.append(text(label, 12, t.SEMI, fg))
    return ft.Container(
        content=ft.Row(parts, spacing=5, tight=True),
        bgcolor=bg,
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
    )


def status_pill(status):
    label, bg, fg = t.STATUS_STYLES.get(status, (status.title(), t.INFO_SOFT, t.INFO))
    return pill(label, bg, fg)


def claim_pill(status):
    label, bg, fg = t.CLAIM_STYLES.get(status, (status.title(), t.INFO_SOFT, t.INFO))
    return pill(label, bg, fg)


def category_pill(category):
    icon, bg, fg = t.category_style(category)
    return pill(category, bg, fg, icon)


def icon_line(icon, value, size=13, color=t.MUTED):
    """Small icon followed by one line of text."""
    return ft.Row(
        [ft.Icon(icon, size=size + 3, color=color),
         ft.Container(one_line(value, size, color=color), expand=True)],
        spacing=6,
    )


def avatar(user_or_name, radius=18):
    name = getattr(user_or_name, "name", None) or str(user_or_name or "?")
    parts = [p for p in name.replace("@", " ").split(" ") if p]
    initials = "".join(p[0] for p in parts[:2]).upper() or "?"
    return ft.CircleAvatar(
        content=text(initials, max(11, radius * 0.72), t.BOLD, t.PRIMARY_DARK),
        bgcolor=t.PRIMARY_SOFT,
        radius=radius,
    )


def notice(message, kind="info", icon=None):
    """Coloured inline message box."""
    bg, fg, default_icon = {
        "info": (t.INFO_SOFT, t.INFO, ft.Icons.INFO_OUTLINE),
        "success": (t.SUCCESS_SOFT, t.SUCCESS, ft.Icons.CHECK_CIRCLE_OUTLINE),
        "warning": (t.ACCENT_SOFT, t.ACCENT, ft.Icons.HOURGLASS_EMPTY),
        "error": (t.DANGER_SOFT, t.DANGER, ft.Icons.ERROR_OUTLINE),
    }[kind]
    return ft.Container(
        content=ft.Row(
            [ft.Icon(icon or default_icon, size=18, color=fg),
             ft.Container(text(message, 13, t.MEDIUM, fg), expand=True)],
            spacing=10, vertical_alignment=ft.CrossAxisAlignment.START),
        bgcolor=bg,
        border_radius=t.RADIUS_SMALL,
        padding=ft.Padding.symmetric(horizontal=14, vertical=12),
    )


def empty_state(icon, title, subtitle, action=None):
    """Friendly placeholder: gradient badge on soft rings, inside a tinted panel."""
    badge = ft.Container(
        content=ft.Stack(
            [
                ft.Container(width=150, height=150, border_radius=75, left=0, top=0,
                             bgcolor=ft.Colors.with_opacity(0.35, t.PRIMARY_SOFT)),
                ft.Container(width=112, height=112, border_radius=56, left=19, top=19,
                             bgcolor=ft.Colors.with_opacity(0.8, t.PRIMARY_SOFT)),
                ft.Container(width=14, height=14, border_radius=7, left=118, top=26,
                             bgcolor=t.ACCENT_BRIGHT),
                ft.Container(width=8, height=8, border_radius=4, left=22, top=112,
                             bgcolor=ft.Colors.with_opacity(0.6, t.ACCENT_BRIGHT)),
                ft.Container(ft.Icon(icon, size=36, color=t.ON_PRIMARY), gradient=t.brand_gradient(),
                             width=80, height=80, border_radius=26, alignment=ft.Alignment.CENTER,
                             shadow=t.lifted_shadow(), left=35, top=35),
            ]),
        width=150, height=150,
    )
    parts = [
        badge,
        text(title, 19, t.BOLD),
        ft.Container(muted(subtitle, 14, text_align=ft.TextAlign.CENTER), width=460),
    ]
    if action:
        parts.append(ft.Container(action, padding=ft.Padding.only(top=8)))
    return ft.Container(
        content=ft.Container(
            content=ft.Column(parts, spacing=10, tight=True,
                              horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.Padding.symmetric(horizontal=48, vertical=44),
            border_radius=t.RADIUS + 6,
            border=ft.Border.all(1, t.BORDER),
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER, end=ft.Alignment.BOTTOM_CENTER,
                colors=[t.SURFACE, t.SURFACE_ALT]),
            shadow=t.soft_shadow(),
        ),
        alignment=ft.Alignment.CENTER,
        padding=ft.Padding.symmetric(horizontal=20, vertical=24),
        expand=True,
    )


def stat_tile(value, label, icon, bg, fg, expand=True):
    """Number + caption with a tinted icon box. Used for small summaries at the top of a page."""
    return ft.Container(
        content=ft.Row(
            [ft.Container(ft.Icon(icon, size=22, color=fg), bgcolor=bg, width=46, height=46,
                          border_radius=14, alignment=ft.Alignment.CENTER),
             ft.Column([text(value, 24, t.BOLD), muted(label, 12)], spacing=0)],
            spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=t.SURFACE, border=ft.Border.all(1, t.BORDER), border_radius=16,
        padding=ft.Padding.symmetric(horizontal=16, vertical=14), expand=expand,
        shadow=t.soft_shadow(),
    )


def section_title(number, title, hint=None):
    """Numbered step heading used to break a long form into parts."""
    parts = [text(title, 15, t.SEMI)]
    if hint:
        parts.append(muted(hint, 12))
    return ft.Row(
        [ft.Container(text(str(number), 13, t.BOLD, t.ON_PRIMARY), gradient=t.brand_gradient(),
                      width=28, height=28, border_radius=9, alignment=ft.Alignment.CENTER),
         ft.Column(parts, spacing=0, tight=True)],
        spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def step_strip(steps):
    """Row of small 'how it works' cards. steps: list of (icon, title, caption)."""
    cards = []
    for index, (icon, title, caption) in enumerate(steps, start=1):
        cards.append(ft.Container(
            content=ft.Row(
                [ft.Container(ft.Icon(icon, size=20, color=t.PRIMARY), bgcolor=t.PRIMARY_SOFT,
                              width=42, height=42, border_radius=13, alignment=ft.Alignment.CENTER),
                 ft.Column([text(f"{index}. {title}", 13, t.SEMI), muted(caption, 12)],
                           spacing=1, expand=True)],
                spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=t.SURFACE, border=ft.Border.all(1, t.BORDER), border_radius=14,
            padding=ft.Padding.symmetric(horizontal=14, vertical=12), expand=True,
        ))
    return ft.Row(cards, spacing=12)


def info_chip(icon, value, color=t.FAINT):
    """Very small bordered chip for technical notes (e.g. hash-index timings)."""
    return ft.Container(
        content=ft.Row([ft.Icon(icon, size=13, color=color), text(value, 11, t.MEDIUM, color)],
                       spacing=5, tight=True),
        bgcolor=t.SURFACE, border=ft.Border.all(1, t.BORDER), border_radius=20,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
    )


def loading(message="Loading..."):
    return ft.Container(
        content=ft.Column(
            [ft.ProgressRing(width=30, height=30, stroke_width=3, color=t.PRIMARY),
             muted(message)],
            spacing=14, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        alignment=ft.Alignment.CENTER,
        padding=40,
        expand=True,
    )


def divider():
    return ft.Divider(height=1, thickness=1, color=t.BORDER)


def photo(app, image_key, category, max_side=640, width=None, height=None, expand=None,
          radius=0, icon_size=42):
    """Category-tinted placeholder that swaps to the real photo once it is loaded
    (from S3 or the local cache) in the background."""
    icon, bg, fg = t.category_style(category)
    holder = ft.Container(
        content=ft.Icon(icon, size=icon_size, color=fg),
        alignment=ft.Alignment.CENTER,
        bgcolor=bg,
        width=width,
        height=height,
        expand=expand,
        border_radius=radius,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )
    if image_key:
        async def load():
            data = await asyncio.to_thread(image_service.get_image, image_key, max_side)
            if data:
                holder.alignment = None
                holder.content = ft.Image(src=data, fit=ft.BoxFit.COVER, gapless_playback=True)
                app.page.update()

        app.page.run_task(load)
    return holder
