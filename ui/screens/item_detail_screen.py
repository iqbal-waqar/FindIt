"""One found item: photo, details, contact, claims (queue) and history (linked list)."""
import flet as ft

from config.constants import STATUS_AVAILABLE, STATUS_CLAIMED, STATUS_RETURNED
from services import claim_service, history_service, post_service
from ui import theme as t
from ui import widgets as w
from ui.base import Screen, friendly_error, safe
from ui.components.contact_box import contact_box
from ui.components.timeline import timeline_card
from utils.time_utils import format_date, time_ago

_BACK_LABELS = {"feed": "Back to feed", "my_posts": "Back to my posts",
                "my_claims": "Back to my claims", "alerts": "Back to lost alerts"}


class ItemDetailScreen(Screen):
    def __init__(self, app, item_id, back="feed"):
        super().__init__(app)
        self.item_id = item_id
        self.back = back if back in _BACK_LABELS else "feed"
        self.nav_key = self.back
        self.item = None
        self.queue = None
        self.body = ft.Container(w.loading("Loading item..."), expand=True)

    def build(self):
        back = w.link_button(_BACK_LABELS[self.back], ft.Icons.ARROW_BACK,
                             lambda e: self.app.navigate(self.back), t.MUTED)
        return ft.Column([ft.Row([back]), self.body], spacing=10, expand=True)

    # ---------- data ----------
    def _fetch(self):
        item = post_service.get_item(self.item_id)
        if item is None:
            return None
        is_finder = item.finder_uid == self.user.uid
        return {
            "item": item,
            "is_finder": is_finder,
            "timeline": history_service.get_timeline(item.item_id),
            "queue": claim_service.get_claim_queue(item.item_id) if is_finder else None,
            "accepted": claim_service.accepted_claim(item.item_id)
            if is_finder and item.status != STATUS_AVAILABLE else None,
            "my_claim": None if is_finder else claim_service.my_claim(self.user, item.item_id),
        }

    async def load(self):
        self._render(await self.app.io(self._fetch))

    async def reload(self):
        await self.load()
        await self.app.refresh_badges()
        self.page.update()

    # ---------- layout ----------
    def _render(self, data):
        if data is None:
            self.body.content = w.empty_state(
                ft.Icons.SEARCH_OFF, "This item is no longer here",
                "The finder may have removed the post.",
                w.primary_button("Back to feed", on_click=lambda e: self.app.navigate("feed")))
            self.page.update()
            return

        self.item = item = data["item"]
        self.queue = data["queue"]

        left = ft.Column(
            [
                w.photo(self.app, item.image_key, item.category, max_side=1100,
                        width=460, height=340, radius=t.RADIUS, icon_size=64),
                timeline_card(data["timeline"]),
            ],
            spacing=18, width=460,
        )
        action = self._finder_panel(data) if data["is_finder"] else self._visitor_panel(data)
        right = ft.Column([self._info_card(item), action], spacing=18, expand=True)

        self.body.content = ft.Column(
            [ft.Row([left, right], spacing=24, vertical_alignment=ft.CrossAxisAlignment.START),
             ft.Container(height=24)],
            scroll=ft.ScrollMode.AUTO, expand=True)
        self.page.update()

    def _fact(self, icon, label, value):
        return ft.Row(
            [
                ft.Container(ft.Icon(icon, size=18, color=t.PRIMARY), bgcolor=t.PRIMARY_SOFT,
                             width=36, height=36, border_radius=10, alignment=ft.Alignment.CENTER),
                ft.Column([w.text(label, 11, t.SEMI, t.FAINT), w.text(value, 14, t.MEDIUM)],
                          spacing=0, expand=True),
            ],
            spacing=12,
        )

    def _info_card(self, item):
        facts = ft.Column(
            [
                ft.Row([ft.Container(self._fact(ft.Icons.PLACE_OUTLINED, "FOUND AT", item.full_location), expand=True),
                        ft.Container(self._fact(ft.Icons.EVENT_OUTLINED, "DATE FOUND", format_date(item.date_found)), expand=True)],
                       spacing=16),
                ft.Row([ft.Container(self._fact(ft.Icons.PERSON_OUTLINE, "POSTED BY", item.finder_name), expand=True),
                        ft.Container(self._fact(ft.Icons.ACCESS_TIME, "POSTED", time_ago(item.created_at)), expand=True)],
                       spacing=16),
            ],
            spacing=14,
        )
        parts = [
            ft.Row([w.status_pill(item.status), w.category_pill(item.category)], spacing=8),
            w.text(item.title, 26, t.BOLD),
            facts,
        ]
        if item.description:
            parts += [w.divider(), w.text("Description", 13, t.SEMI, t.MUTED),
                      w.text(item.description, 14, selectable=True)]
        parts.append(contact_box(self.app, "CONTACT THE FINDER", item.finder_name,
                                 item.contact_info, item.finder_email))
        return w.card(ft.Column(parts, spacing=14, tight=True))

    # ---------- visitor (possible owner) ----------
    def _visitor_panel(self, data):
        item, claim = data["item"], data["my_claim"]
        parts = [w.subheading("Is this yours?")]
        if claim is not None:
            parts.append(ft.Row([w.muted("Your claim:"), w.claim_pill(claim.status)], spacing=8))
            message = {
                "pending": "Your claim is waiting in the queue. The finder reviews claims in the "
                           "order they arrive. You can also contact them directly.",
                "accepted": "The finder accepted your claim. Contact them to arrange the hand-over.",
                "rejected": "The finder did not accept this claim. If you think that is a mistake, "
                            "contact them directly with more proof.",
            }[claim.status]
            kind = {"pending": "warning", "accepted": "success", "rejected": "error"}[claim.status]
            parts.append(w.notice(message, kind))
            parts.append(w.muted(f"You wrote: \"{claim.proof_message}\"", 13))
        elif item.status == STATUS_AVAILABLE:
            parts.append(w.muted(
                "Send a claim with something only the owner would know. "
                "The finder checks it before handing the item over.", 14))
            parts.append(ft.Row([w.primary_button("This is mine!", ft.Icons.FRONT_HAND_OUTLINED,
                                                  on_click=self.open_claim_dialog)]))
        elif item.status == STATUS_CLAIMED:
            parts.append(w.notice("The finder has accepted another person's claim for this item.", "info"))
        else:
            parts.append(w.notice("This item has been returned to its owner.", "success"))
        return w.card(ft.Column(parts, spacing=12, tight=True))

    def open_claim_dialog(self, e=None):
        proof = w.text_field(
            "e.g. The wallet has my ID card and a bank card with the name ...",
            multiline=True, min_lines=4, max_lines=6, autofocus=True)
        error = ft.Container(visible=False)
        send_button = w.primary_button("Send claim", ft.Icons.SEND)

        async def send(e):
            send_button.disabled = True
            self.page.update()
            try:
                await self.app.io(claim_service.submit_claim, self.user, self.item, proof.value)
            except Exception as problem:
                error.content = w.notice(friendly_error(problem), "error")
                error.visible = True
                send_button.disabled = False
                self.page.update()
                return
            self.app.close_dialog(dialog)
            self.app.toast("Claim sent. The finder will review it.", "success")
            await self.reload()

        send_button.on_click = send
        dialog = ft.AlertDialog(
            modal=True,
            bgcolor=t.SURFACE,
            shape=ft.RoundedRectangleBorder(radius=18),
            title=w.text("Claim this item", 19, t.BOLD),
            content=ft.Container(
                width=460,
                content=ft.Column(
                    [w.muted("Describe something that proves it is yours: what is inside, a mark, "
                             "a serial number, the lock-screen photo...", 13),
                     proof, error],
                    spacing=12, tight=True),
            ),
            actions=[w.outline_button("Cancel", on_click=lambda e: self.app.close_dialog(dialog)),
                     send_button],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app.open_dialog(dialog)

    # ---------- finder ----------
    def _claim_view(self, claim, label):
        contact_bits = [claim.claimer_email] + ([claim.claimer_phone] if claim.claimer_phone else [])
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row([w.text(label, 11, t.SEMI, t.FAINT), ft.Container(expand=True),
                            w.text(time_ago(claim.created_at), 12, color=t.FAINT)]),
                    ft.Row([w.avatar(claim.claimer_name, 20),
                            ft.Column([w.text(claim.claimer_name, 14, t.SEMI),
                                       w.text("  -  ".join(contact_bits), 12, color=t.MUTED, selectable=True)],
                                      spacing=1, expand=True)], spacing=12),
                    ft.Container(w.text(f"\"{claim.proof_message}\"", 14, selectable=True),
                                 bgcolor=t.SURFACE, border=ft.Border.all(1, t.BORDER),
                                 border_radius=t.RADIUS_SMALL, padding=12),
                ],
                spacing=10, tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            bgcolor=t.SURFACE_ALT, border=ft.Border.all(1, t.BORDER),
            border_radius=t.RADIUS_SMALL + 4, padding=16,
        )

    def _finder_panel(self, data):
        item, queue, accepted = data["item"], data["queue"], data["accepted"]
        waiting = len(queue)
        header = ft.Row(
            [w.subheading("Claims on your post"), ft.Container(expand=True),
             w.pill(f"queue  -  {waiting} waiting", t.SURFACE_ALT, t.MUTED)],
            vertical_alignment=ft.CrossAxisAlignment.CENTER)
        parts = [header]

        if item.status == STATUS_AVAILABLE:
            if queue.is_empty():
                parts.append(w.muted("No one has claimed this item yet. You will see requests here, "
                                     "first come first served.", 14))
            else:
                parts.append(self._claim_view(queue.peek(), "NEXT IN THE QUEUE"))
                if waiting > 1:
                    parts.append(w.muted(
                        f"{waiting - 1} more claim{'s' if waiting > 2 else ''} waiting behind this one.", 13))
                parts.append(ft.Row(
                    [w.primary_button("Accept - it is theirs", ft.Icons.CHECK, on_click=self.accept_claim),
                     w.outline_button("Not theirs, next", ft.Icons.SKIP_NEXT, on_click=self.reject_claim)],
                    spacing=10, wrap=True))
        elif item.status == STATUS_CLAIMED:
            if accepted is not None:
                parts.append(self._claim_view(accepted, "ACCEPTED CLAIM"))
            parts.append(w.notice("Meet the owner and hand the item over, then mark it as returned.", "info"))
            parts.append(ft.Row(
                [w.primary_button("Mark as returned", ft.Icons.VERIFIED_OUTLINED, on_click=self.mark_returned),
                 w.outline_button("Reopen for claims", ft.Icons.REPLAY, on_click=self.reopen)],
                spacing=10, wrap=True))
        elif item.status == STATUS_RETURNED:
            parts.append(w.notice("You returned this item to its owner. Thank you!", "success"))

        parts += [w.divider(),
                  ft.Row([w.link_button("Delete this post", ft.Icons.DELETE_OUTLINE,
                                        self.ask_delete, t.DANGER)])]
        return w.card(ft.Column(parts, spacing=14, tight=True))

    @safe
    async def accept_claim(self, e=None):
        claim = self.queue.dequeue()            # front of the queue
        await self.app.io(claim_service.accept_claim, self.user, self.item, claim)
        self.app.toast(f"Accepted {claim.claimer_name}'s claim", "success")
        await self.reload()

    @safe
    async def reject_claim(self, e=None):
        claim = self.queue.dequeue()
        await self.app.io(claim_service.reject_claim, self.user, self.item, claim)
        await self.reload()

    @safe
    async def mark_returned(self, e=None):
        await self.app.io(claim_service.mark_returned, self.user, self.item)
        self.app.toast("Marked as returned", "success")
        await self.reload()

    @safe
    async def reopen(self, e=None):
        await self.app.io(claim_service.reopen_item, self.user, self.item)
        self.app.toast("The item is open for claims again")
        await self.reload()

    def ask_delete(self, e=None):
        self.app.confirm(
            "Delete this post?",
            "The item, its photo, claims and history will be removed for everyone.",
            "Delete", self._delete, danger=True)

    @safe
    async def _delete(self):
        await self.app.io(post_service.delete_item, self.user, self.item)
        self.app.toast("Post deleted")
        self.app.navigate("my_posts")
