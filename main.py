import flet as ft
from datetime import datetime
import uuid

import db

# ══════════════════════════════════════════════
#  COLORS
# ══════════════════════════════════════════════
BG        = "#0F1A14"
SURFACE   = "#152019"
CARD      = "#1A2C21"
CARD_LT   = "#213629"
ACCENT    = "#4ECDC4"
ACCENT_BG = "#0F3530"
TEXT      = "#EEF5F2"
TEXT_SUB  = "#628F86"
TEXT_FAINT= "#354F47"
BUBBLE_ME = "#1B4434"
BUBBLE_OB = "#111D16"
DANGER    = "#D95F5F"

PALETTE = ["#4ECDC4", "#5BA4CF", "#9B7BC4", "#C4876B", "#6BC4A0", "#C4AE6B"]


# ══════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════
def now_time():
    t = datetime.now()
    return t.strftime("%I:%M %p").lstrip("0")

def today_label():
    now = datetime.now()
    return f"{now.day} {now.strftime('%B')}  ·  {now.strftime('%A')}"


# ══════════════════════════════════════════════
#  APP
# ══════════════════════════════════════════════
def main(page: ft.Page):
    page.title = "Talk to Yourself"
    page.bgcolor = BG
    page.padding = 0
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 400
    page.window_height = 860
    page.window_resizable = True

    # Initialize SQLite (Android-compatible path via FLET_APP_STORAGE_DATA)
    db.init_db()
    store = db.load_conversations(PALETTE)
    cur = {"id": None, "title": ""}

    def get_convo(cid):
        return next((c for c in store if c["id"] == cid), None)

    def snack(msg, color=ACCENT):
        page.open(ft.SnackBar(
            content=ft.Text(msg, color=BG, weight=ft.FontWeight.W_500, size=13),
            bgcolor=color,
            duration=2000,
        ))

    # ──────────────────────────────────────────
    #  NEW CONVERSATION DIALOG
    # ──────────────────────────────────────────
    def open_new_convo_dialog():
        name_field = ft.TextField(
            hint_text="e.g. Morning thoughts, Work stress...",
            hint_style=ft.TextStyle(color=TEXT_FAINT, size=12),
            border_color=CARD_LT,
            focused_border_color=ACCENT,
            color=TEXT,
            cursor_color=ACCENT,
            bgcolor=CARD_LT,
            border_radius=12,
            content_padding=ft.padding.symmetric(horizontal=14, vertical=12),
            autofocus=True,
        )
        dlg_ref = [None]

        def close(e=None):
            dlg_ref[0].open = False
            page.update()

        def create(e):
            name = name_field.value.strip()
            if not name:
                name_field.error_text = "Please enter a name"
                page.update()
                return
            new_id = str(uuid.uuid4())
            color = PALETTE[len(store) % len(PALETTE)]
            store.append({"id": new_id, "title": name, "color": color, "messages": []})
            db.insert_conversation(new_id, name, color)
            close()
            cur["id"] = new_id
            cur["title"] = name
            page.go("/chat")

        dlg_ref[0] = ft.AlertDialog(
            modal=True,
            bgcolor=CARD,
            shape=ft.RoundedRectangleBorder(radius=20),
            title=ft.Text("New Conversation", color=TEXT, size=17, weight=ft.FontWeight.W_600),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Give it a name", size=12, color=TEXT_SUB),
                        name_field,
                    ],
                    spacing=8,
                ),
                padding=ft.padding.only(top=4),
                width=300,
            ),
            actions=[
                ft.TextButton("Cancel", style=ft.ButtonStyle(color=TEXT_SUB), on_click=close),
                ft.TextButton("Create", style=ft.ButtonStyle(color=ACCENT), on_click=create),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.open(dlg_ref[0])

    # ──────────────────────────────────────────
    #  HOME VIEW
    # ──────────────────────────────────────────
    def build_home():
        hour = datetime.now().hour
        greeting = (
            "Good morning" if hour < 12
            else "Good afternoon" if hour < 18
            else "Good evening"
        )

        def open_convo(c):
            cur["id"] = c["id"]
            cur["title"] = c["title"]
            page.go("/chat")

        def preview_text(c):
            msgs = c["messages"]
            if not msgs:
                return "No messages yet"
            return msgs[-1]["text"]

        def preview_time(c):
            msgs = c["messages"]
            return msgs[-1]["time"] if msgs else ""

        def convo_card(c):
            initial = c["title"][0].upper()
            n = len(c["messages"])
            return ft.Container(
                content=ft.Row(
                    controls=[
                        # Colored avatar
                        ft.Container(
                            content=ft.Text(initial, size=16, weight=ft.FontWeight.BOLD, color=BG),
                            width=46, height=46,
                            bgcolor=c["color"],
                            border_radius=13,
                            alignment=ft.alignment.center,
                        ),
                        # Title + preview
                        ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Text(
                                            c["title"], size=14,
                                            weight=ft.FontWeight.W_600,
                                            color=TEXT, expand=True,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Text(preview_time(c), size=11, color=TEXT_FAINT),
                                    ],
                                ),
                                ft.Text(
                                    preview_text(c), size=12, color=TEXT_SUB,
                                    max_lines=1, overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                            ],
                            spacing=4, expand=True,
                        ),
                        # Message count badge
                        ft.Container(
                            content=ft.Text(str(n), size=10, color=ACCENT, weight=ft.FontWeight.W_700),
                            bgcolor=ACCENT_BG,
                            border_radius=20,
                            padding=ft.padding.symmetric(horizontal=7, vertical=3),
                            visible=n > 0,
                        ),
                    ],
                    spacing=14,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.padding.symmetric(horizontal=16, vertical=14),
                bgcolor=CARD,
                border_radius=16,
                # Colored left accent bar
                border=ft.border.only(left=ft.BorderSide(3, c["color"])),
                on_click=lambda e, c=c: open_convo(c),
                ink=True,
                animate=ft.Animation(120, ft.AnimationCurve.EASE_IN_OUT),
            )

        empty_home = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("✦", size=30, color=TEXT_FAINT),
                    ft.Text("No conversations yet", size=15, color=TEXT_FAINT, weight=ft.FontWeight.W_500),
                    ft.Text(
                        "Tap the button below\nto start talking to yourself.",
                        size=12, color=TEXT_FAINT, text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
            alignment=ft.alignment.center,
            expand=True,
            padding=ft.padding.symmetric(vertical=40),
        )

        list_controls = [convo_card(c) for c in store] if store else [empty_home]

        cards = ft.ListView(
            controls=list_controls,
            expand=True,
            spacing=10,
            padding=ft.padding.symmetric(horizontal=20),
        )

        header = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(greeting, size=13, color=TEXT_SUB),
                    ft.Text("Talk to Yourself", size=26, weight=ft.FontWeight.BOLD, color=TEXT),
                ],
                spacing=3,
            ),
            padding=ft.padding.only(left=24, top=54, right=24, bottom=28),
        )

        section_label = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text("Conversations", size=14, weight=ft.FontWeight.W_600, color=TEXT_SUB),
                    ft.Container(
                        content=ft.Text(str(len(store)), size=11, color=ACCENT, weight=ft.FontWeight.W_700),
                        bgcolor=ACCENT_BG,
                        border_radius=8,
                        padding=ft.padding.symmetric(horizontal=8, vertical=3),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.padding.only(left=24, top=0, right=24, bottom=14),
        )

        new_btn = ft.Container(
            content=ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ADD_ROUNDED, color=BG, size=18),
                        ft.Text("New Conversation", size=14, weight=ft.FontWeight.W_600, color=BG),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                ),
                bgcolor=ACCENT,
                border_radius=14,
                padding=ft.padding.symmetric(vertical=15),
                on_click=lambda e: open_new_convo_dialog(),
                ink=True,
            ),
            padding=ft.padding.only(left=20, top=16, right=20, bottom=36),
            bgcolor=BG,
        )

        return ft.View(
            route="/",
            controls=[
                ft.Column(
                    controls=[header, section_label, cards, new_btn],
                    expand=True,
                    spacing=0,
                )
            ],
            bgcolor=BG,
            padding=0,
        )

    # ──────────────────────────────────────────
    #  CHAT VIEW
    # ──────────────────────────────────────────
    def build_chat():
        convo = get_convo(cur["id"])
        if convo is None:
            return build_home()

        active_role = {"v": "you"}
        you_ref   = ft.Ref[ft.Container]()
        obs_ref   = ft.Ref[ft.Container]()
        list_ref  = ft.Ref[ft.ListView]()
        txt_ref   = ft.Ref[ft.TextField]()

        # ── Helpers ───────────────────────────
        def role_label():
            return "Writing as You..." if active_role["v"] == "you" else "Writing as Observer..."

        def date_sep():
            return ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(height=1, bgcolor=CARD_LT, expand=True),
                        ft.Container(
                            content=ft.Text(
                                today_label(), size=10,
                                color=TEXT_FAINT, weight=ft.FontWeight.W_500,
                            ),
                            padding=ft.padding.symmetric(horizontal=12, vertical=5),
                            bgcolor=CARD, border_radius=20,
                        ),
                        ft.Container(height=1, bgcolor=CARD_LT, expand=True),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                ),
                padding=ft.padding.symmetric(horizontal=16, vertical=10),
            )

        def empty_state():
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("✦", size=26, color=TEXT_FAINT),
                        ft.Text("Start writing", size=14, color=TEXT_FAINT, weight=ft.FontWeight.W_500),
                        ft.Text(
                            "Choose a role below and\nwrite your first message.",
                            size=12, color=TEXT_FAINT, text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=7,
                ),
                alignment=ft.alignment.center,
                padding=ft.padding.symmetric(vertical=70, horizontal=40),
            )

        # ── Role pills ─────────────────────────
        def pill(label, role, ref):
            is_active = active_role["v"] == role
            return ft.Container(
                ref=ref,
                content=ft.Text(
                    label, size=12, weight=ft.FontWeight.W_500,
                    color=BG if is_active else TEXT_SUB,
                ),
                padding=ft.padding.symmetric(horizontal=18, vertical=8),
                bgcolor=ACCENT if is_active else CARD_LT,
                border_radius=20,
                on_click=lambda e, r=role: switch_role(r),
                animate=ft.Animation(180, ft.AnimationCurve.EASE_IN_OUT),
            )

        def switch_role(role):
            active_role["v"] = role
            you_ref.current.bgcolor = ACCENT if role == "you" else CARD_LT
            you_ref.current.content.color = BG if role == "you" else TEXT_SUB
            obs_ref.current.bgcolor = ACCENT if role == "obs" else CARD_LT
            obs_ref.current.content.color = BG if role == "obs" else TEXT_SUB
            txt_ref.current.hint_text = role_label()
            txt_ref.current.focus()
            page.update()

        # ── Message bubble ─────────────────────
        # (delete_message is defined later; closure resolves at call time)
        def message_bubble(msg, show_label=True):
            is_me = msg["role"] == "you"

            bubble = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(msg["text"], size=13.5, color=TEXT, selectable=True),
                        ft.Text(
                            msg["time"], size=10, color=TEXT_SUB,
                            text_align=ft.TextAlign.RIGHT if is_me else ft.TextAlign.LEFT,
                        ),
                    ],
                    spacing=6,
                ),
                padding=ft.padding.symmetric(horizontal=14, vertical=11),
                bgcolor=BUBBLE_ME if is_me else BUBBLE_OB,
                border_radius=ft.border_radius.only(
                    top_left=16, top_right=16,
                    bottom_left=4 if is_me else 16,
                    bottom_right=16 if is_me else 4,
                ),
                width=270,
            )

            row_controls = [
                ft.GestureDetector(
                    content=bubble,
                    on_long_press_end=lambda e, mid=msg["id"]: delete_message(mid),
                )
            ]

            col_controls = []
            if show_label:
                col_controls.append(
                    ft.Row(
                        controls=[
                            ft.Text(
                                "You" if is_me else "Observer",
                                size=10, weight=ft.FontWeight.W_500,
                                color=ACCENT if is_me else TEXT_FAINT,
                            )
                        ],
                        alignment=ft.MainAxisAlignment.END if is_me else ft.MainAxisAlignment.START,
                    )
                )
            col_controls.append(
                ft.Row(
                    controls=row_controls,
                    alignment=ft.MainAxisAlignment.END if is_me else ft.MainAxisAlignment.START,
                )
            )

            return ft.Container(
                content=ft.Column(controls=col_controls, spacing=3),
                padding=ft.padding.only(
                    left=16, right=16,
                    top=8 if show_label else 2,
                    bottom=2,
                ),
            )

        # ── Rebuild message list ───────────────
        def rebuild_messages():
            msgs = convo["messages"]
            controls = [date_sep()]
            if msgs:
                for i, m in enumerate(msgs):
                    prev = msgs[i - 1] if i > 0 else None
                    show_label = prev is None or prev["role"] != m["role"]
                    controls.append(message_bubble(m, show_label))
            else:
                controls.append(empty_state())
            list_ref.current.controls = controls
            page.update()

        # ── Delete a single message ────────────
        def delete_message(mid):
            convo["messages"] = [m for m in convo["messages"] if m["id"] != mid]
            db.delete_message(mid)
            rebuild_messages()
            snack("Message deleted")

        # ── Send ───────────────────────────────
        def send(e=None):
            text = (txt_ref.current.value or "").strip()
            if not text:
                return
            t = now_time()
            new_msg = {
                "id": str(uuid.uuid4()),
                "role": active_role["v"],
                "text": text,
                "time": t,
            }
            msgs = convo["messages"]
            prev = msgs[-1] if msgs else None
            show_label = prev is None or prev["role"] != new_msg["role"]
            is_first = not msgs

            convo["messages"].append(new_msg)
            db.insert_message(convo["id"], new_msg["id"], new_msg["role"], new_msg["text"], new_msg["time"])

            if is_first:
                # Replace empty state with the new bubble
                list_ref.current.controls = [
                    list_ref.current.controls[0],  # keep date_sep
                    message_bubble(new_msg, show_label),
                ]
            else:
                list_ref.current.controls.append(message_bubble(new_msg, show_label))

            txt_ref.current.value = ""
            txt_ref.current.focus()
            snack("Saved")
            page.update()

        # ── Build initial controls ─────────────
        msgs = convo["messages"]
        init_controls = [date_sep()]
        if msgs:
            for i, m in enumerate(msgs):
                prev = msgs[i - 1] if i > 0 else None
                show_label = prev is None or prev["role"] != m["role"]
                init_controls.append(message_bubble(m, show_label))
        else:
            init_controls.append(empty_state())

        msg_list = ft.ListView(
            ref=list_ref,
            controls=init_controls,
            expand=True,
            spacing=0,
            padding=ft.padding.only(top=4, bottom=12),
            auto_scroll=True,
        )

        # ── Input area ─────────────────────────
        txt_input = ft.TextField(
            ref=txt_ref,
            hint_text=role_label(),
            hint_style=ft.TextStyle(color=TEXT_FAINT, size=13),
            border=ft.InputBorder.NONE,
            bgcolor=ft.Colors.TRANSPARENT,
            color=TEXT,
            text_size=14,
            cursor_color=ACCENT,
            expand=True,
            multiline=True,
            max_lines=4,
            min_lines=1,
            content_padding=ft.padding.only(left=2, top=4, bottom=4),
            shift_enter=True,
            on_submit=send,
        )

        send_btn = ft.Container(
            content=ft.Icon(ft.Icons.SEND_ROUNDED, color=BG, size=17),
            width=40, height=40,
            bgcolor=ACCENT,
            border_radius=12,
            alignment=ft.alignment.center,
            on_click=send,
            ink=True,
        )

        input_area = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            pill("You", "you", you_ref),
                            pill("Observer", "obs", obs_ref),
                            ft.Container(expand=True),
                            ft.Text(
                                "Hold to delete a message",
                                size=10, color=TEXT_FAINT,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=[txt_input, send_btn],
                            vertical_alignment=ft.CrossAxisAlignment.END,
                            spacing=10,
                        ),
                        bgcolor=CARD_LT,
                        border_radius=16,
                        padding=ft.padding.only(left=14, top=8, right=8, bottom=8),
                    ),
                ],
                spacing=10,
            ),
            padding=ft.padding.only(left=16, top=12, right=16, bottom=32),
            bgcolor=SURFACE,
        )

        # ── Conversation actions ───────────────
        def confirm_delete_convo(e=None):
            dlg_ref = [None]

            def do_delete(e):
                cid = convo["id"]
                store.remove(convo)
                db.delete_conversation(cid)
                if cur["id"] == cid:
                    cur["id"] = None
                    cur["title"] = ""
                dlg_ref[0].open = False
                page.update()
                page.go("/")

            dlg_ref[0] = ft.AlertDialog(
                modal=True,
                bgcolor=CARD,
                shape=ft.RoundedRectangleBorder(radius=20),
                title=ft.Text("Delete Conversation", color=TEXT, size=16, weight=ft.FontWeight.W_600),
                content=ft.Text(
                    f'Delete "{convo["title"]}"?\nThis cannot be undone.',
                    color=TEXT_SUB, size=13,
                ),
                actions=[
                    ft.TextButton("Cancel", style=ft.ButtonStyle(color=TEXT_SUB),
                                  on_click=lambda e: close_dlg(dlg_ref[0])),
                    ft.TextButton("Delete", style=ft.ButtonStyle(color=DANGER),
                                  on_click=do_delete),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            page.open(dlg_ref[0])

        def confirm_clear(e=None):
            dlg_ref = [None]

            def do_clear(e):
                convo["messages"].clear()
                db.clear_messages(convo["id"])
                dlg_ref[0].open = False
                page.update()
                rebuild_messages()

            dlg_ref[0] = ft.AlertDialog(
                modal=True,
                bgcolor=CARD,
                shape=ft.RoundedRectangleBorder(radius=20),
                title=ft.Text("Clear Messages", color=TEXT, size=16, weight=ft.FontWeight.W_600),
                content=ft.Text(
                    "Remove all messages in this conversation?",
                    color=TEXT_SUB, size=13,
                ),
                actions=[
                    ft.TextButton("Cancel", style=ft.ButtonStyle(color=TEXT_SUB),
                                  on_click=lambda e: close_dlg(dlg_ref[0])),
                    ft.TextButton("Clear", style=ft.ButtonStyle(color=DANGER),
                                  on_click=do_clear),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            page.open(dlg_ref[0])

        def close_dlg(dlg):
            dlg.open = False
            page.update()

        # ── Top bar ────────────────────────────
        top_bar = ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED,
                        icon_color=TEXT,
                        icon_size=20,
                        on_click=lambda e: page.go("/"),
                        style=ft.ButtonStyle(padding=ft.padding.all(8)),
                    ),
                    # Colored dot matching avatar
                    ft.Container(
                        width=8, height=8,
                        bgcolor=convo["color"],
                        border_radius=4,
                    ),
                    ft.Container(width=6),
                    ft.Text(
                        cur["title"], size=16,
                        weight=ft.FontWeight.W_600,
                        color=TEXT, expand=True,
                    ),
                    ft.PopupMenuButton(
                        icon=ft.Icons.MORE_VERT_ROUNDED,
                        icon_color=TEXT_SUB,
                        icon_size=22,
                        items=[
                            ft.PopupMenuItem(text="Clear messages", on_click=confirm_clear),
                            ft.PopupMenuItem(text="Delete conversation", on_click=confirm_delete_convo),
                        ],
                        style=ft.ButtonStyle(padding=ft.padding.all(8)),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.only(left=10, top=46, right=12, bottom=10),
            bgcolor=SURFACE,
        )

        return ft.View(
            route="/chat",
            controls=[
                ft.Column(
                    controls=[top_bar, msg_list, input_area],
                    expand=True,
                    spacing=0,
                )
            ],
            bgcolor=BG,
            padding=0,
        )

    # ──────────────────────────────────────────
    #  ROUTING
    # ──────────────────────────────────────────
    def route_change(e):
        page.views.clear()
        if page.route == "/":
            store.clear()
            store.extend(db.load_conversations(PALETTE))
            page.views.append(build_home())
        elif page.route == "/chat":
            page.views.append(build_chat())
        page.update()

    def view_pop(e):
        page.views.pop()
        page.go(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go("/")


ft.app(target=main)
