"""Draws an item's history by walking the HistoryLinkedList node by node."""
import flet as ft

from config.constants import (EVENT_CLAIM_ACCEPTED, EVENT_CLAIM_REJECTED,
                              EVENT_CLAIM_REQUESTED, EVENT_POSTED, EVENT_REOPENED,
                              EVENT_RETURNED)
from services import history_service
from ui import theme as t
from ui import widgets as w
from utils.time_utils import format_datetime

_EVENT_STYLE = {
    EVENT_POSTED: (ft.Icons.ADD_LOCATION_ALT_OUTLINED, t.PRIMARY_SOFT, t.PRIMARY),
    EVENT_CLAIM_REQUESTED: (ft.Icons.FRONT_HAND_OUTLINED, t.ACCENT_SOFT, t.ACCENT),
    EVENT_CLAIM_ACCEPTED: (ft.Icons.HOW_TO_REG_OUTLINED, t.SUCCESS_SOFT, t.SUCCESS),
    EVENT_CLAIM_REJECTED: (ft.Icons.CLOSE, t.DANGER_SOFT, t.DANGER),
    EVENT_REOPENED: (ft.Icons.REPLAY, t.INFO_SOFT, t.INFO),
    EVENT_RETURNED: (ft.Icons.VERIFIED_OUTLINED, t.SUCCESS_SOFT, t.SUCCESS),
}


def _node_row(event, is_last):
    icon, bg, fg = _EVENT_STYLE.get(event.event_type, (ft.Icons.CIRCLE_OUTLINED, t.INFO_SOFT, t.INFO))
    marker = ft.Column(
        [
            ft.Container(ft.Icon(icon, size=16, color=fg), bgcolor=bg, width=32, height=32,
                         border_radius=16, alignment=ft.Alignment.CENTER),
            ft.Container(width=2, height=30, bgcolor=t.BORDER, visible=not is_last),
        ],
        spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
    body = ft.Column(
        [
            w.text(history_service.label_for(event.event_type), 14, t.SEMI),
            w.muted(event.message, 13),
            w.text(format_datetime(event.created_at), 11, color=t.FAINT),
        ],
        spacing=2, tight=True, expand=True,
    )
    return ft.Row([marker, body], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START)


def timeline_card(history):
    """history: HistoryLinkedList (oldest event at the head)."""
    rows = []
    node = history.head
    while node is not None:                      # linked-list traversal
        rows.append(_node_row(node.event, node.next is None))
        node = node.next

    header = ft.Row(
        [w.subheading("Item history"),
         ft.Container(expand=True),
         w.pill(f"linked list  -  {len(history)} nodes", t.SURFACE_ALT, t.MUTED)],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )
    body = ft.Column(rows, spacing=4) if rows else w.muted("No history yet.")
    return w.card(ft.Column([header, body], spacing=16, tight=True))
