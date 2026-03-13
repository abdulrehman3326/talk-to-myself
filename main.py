import flet as ft
from datetime import datetime
import uuid

import db

# ══════════════════════════════════════════════
#  COLORS  —  Deep Forest Glassmorphism
# ══════════════════════════════════════════════
BG         = "#091210"   # deepest base
SURFACE    = "#0D1A14"   # bars / panels
CARD       = "#112119"   # card base
CARD_LT    = "#1A2E22"   # lighter surface
ACCENT     = "#4ECDC4"   # teal primary
ACCENT_DIM = "#2B7A72"   # muted teal
ACCENT_BG  = "#0A2926"   # teal bg tint
TEXT       = "#EAF4F0"   # near-white
TEXT_SUB   = "#5E8A81"   # secondary
TEXT_FAINT = "#2C4239"   # very faint
BUBBLE_ME  = "#133426"   # "You" bubble
BUBBLE_OB  = "#0C1810"   # "Observer" bubble
DANGER     = "#D95F5F"

# ── Glass tokens (ARGB hex: #AARRGGBB) ────────
# alpha values: 14=8%  1A=10%  26=15%  33=20%  4D=30%  66=40%
GB_CARD   = "#264ECDC4"   # glass card border   — 15% teal
GB_BUBBLE = "#334ECDC4"   # You bubble border   — 20% teal
GB_OBS    = "#14FFFFFF"   # Observer border     — 8% white
GB_INPUT  = "#1A4ECDC4"   # input wrapper       — 10% teal
SHINE     = "#14FFFFFF"   # top-edge shine      — 8% white
SHADOW    = "#50000000"   # drop shadow         — 31% black

PALETTE = ["#4ECDC4", "#5BA4CF", "#9B7BC4", "#C4876B", "#6BC4A0", "#C4AE6B"]
# Per-palette glass borders (matching each avatar color, 20% opacity)
PALETTE_GLASS = ["#334ECDC4", "#335BA4CF", "#339B7BC4",
                 "#33C4876B", "#336BC4A0", "#33C4AE6B"]


# ══════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════
def now_time():
    return datetime.now().strftime("%I:%M %p").lstrip("0")

def today_label():
    now = datetime.now()
    return f"{now.day} {now.strftime('%B')}  ·  {now.strftime('%A')}"

def glass_shadow(blur=20, spread=-2, y=6, opacity=SHADOW):
    return ft.BoxShadow(blur_radius=blur, spread_radius=spread,
                        color=opacity, offset=ft.Offset(0, y))

def card_shadow():
    return [
        ft.BoxShadow(blur_radius=24, spread_radius=-4,
                     color="#40000000", offset=ft.Offset(0, 8)),
        ft.BoxShadow(blur_radius=6, spread_radius=-2,
                     color="#20000000", offset=ft.Offset(0, 2)),
    ]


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

    try:
        db.init_db()
        store = db.load_conversations(PALETTE)
    except Exception:
        store = []
    cur = {"id": None, "title": ""}

    def get_convo(cid):
        return next((c for c in store if c["id"] == cid), None)

    def snack(msg, color=ACCENT):
        page.open(ft.SnackBar(
            content=ft.Text(msg, color=BG, weight=ft.FontWeight.W_600, size=13),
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
            border_color=ACCENT_DIM,
            focused_border_color=ACCENT,
            color=TEXT,
            cursor_color=ACCENT,
            bgcolor=CARD_LT,
            border_radius=14,
            content_padding=ft.padding.symmetric(horizontal=16, vertical=13),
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
            shape=ft.RoundedRectangleBorder(radius=24),
            title=ft.Text("New Conversation", color=TEXT, size=17,
                          weight=ft.FontWeight.W_600),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Give it a name", size=12, color=TEXT_SUB),
                        name_field,
                    ],
                    spacing=10,
                ),
                padding=ft.padding.only(top=4),
                width=300,
            ),
            actions=[
                ft.TextButton("Cancel",
                              style=ft.ButtonStyle(color=TEXT_SUB), on_click=close),
                ft.TextButton("Create",
                              style=ft.ButtonStyle(color=ACCENT), on_click=create),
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
            return msgs[-1]["text"] if msgs else "No messages yet"

        def preview_time(c):
            msgs = c["messages"]
            return msgs[-1]["time"] if msgs else ""

        def palette_glass(c):
            idx = PALETTE.index(c["color"]) if c["color"] in PALETTE else 0
            return PALETTE_GLASS[idx]

        def convo_card(c):
            initial = c["title"][0].upper()
            n = len(c["messages"])
            glass_border_color = palette_glass(c)

            avatar = ft.Stack(
                controls=[
                    ft.Container(
                        width=48, height=48,
                        bgcolor=c["color"],
                        border_radius=14,
                        opacity=0.92,
                    ),
                    ft.Container(
                        content=ft.Text(initial, size=17,
                                        weight=ft.FontWeight.BOLD, color=BG),
                        width=48, height=48,
                        alignment=ft.alignment.center,
                    ),
                ],
                width=48, height=48,
            )

            badge = ft.Container(
                content=ft.Text(str(n), size=10, color=ACCENT,
                                weight=ft.FontWeight.W_700),
                bgcolor=ACCENT_BG,
                border_radius=20,
                padding=ft.padding.symmetric(horizontal=8, vertical=4),
                border=ft.border.all(1, GB_CARD),
                visible=n > 0,
            )

            inner = ft.Row(
                controls=[
                    avatar,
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
                                    ft.Text(preview_time(c), size=11,
                                            color=TEXT_FAINT),
                                ],
                            ),
                            ft.Text(
                                preview_text(c), size=12, color=TEXT_SUB,
                                max_lines=1, overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                        spacing=5, expand=True,
                    ),
                    badge,
                ],
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )

            return ft.Container(
                content=ft.Stack(
                    controls=[
                        # Base glass card
                        ft.Container(
                            content=inner,
                            padding=ft.padding.symmetric(horizontal=16, vertical=14),
                            bgcolor=CARD,
                            border_radius=18,
                            border=ft.border.all(1, glass_border_color),
                            shadow=card_shadow(),
                        ),
                        # Top-edge shine strip
                        ft.Container(
                            height=1,
                            bgcolor=SHINE,
                            margin=ft.margin.only(left=1, right=1, top=1),
                            border_radius=ft.border_radius.only(
                                top_left=18, top_right=18),
                        ),
                    ],
                ),
                on_click=lambda e, c=c: open_convo(c),
                animate=ft.Animation(140, ft.AnimationCurve.EASE_IN_OUT),
            )

        # ── Empty home ────────────────────────
        empty_home = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Text("✦", size=32, color=TEXT_FAINT),
                        padding=ft.padding.only(bottom=4),
                    ),
                    ft.Text("No conversations yet", size=15,
                            color=TEXT_FAINT, weight=ft.FontWeight.W_500),
                    ft.Text(
                        "Tap the button below\nto start talking to yourself.",
                        size=12, color=TEXT_FAINT,
                        text_align=ft.TextAlign.CENTER,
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

        # ── Header ────────────────────────────
        header = ft.Container(
            content=ft.Stack(
                controls=[
                    # Subtle gradient tint over header
                    ft.Container(
                        gradient=ft.LinearGradient(
                            begin=ft.alignment.top_center,
                            end=ft.alignment.bottom_center,
                            colors=["#0F2A1E", BG],
                        ),
                        expand=True,
                        border_radius=ft.border_radius.only(
                            bottom_left=28, bottom_right=28),
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(greeting, size=13, color=TEXT_SUB,
                                        weight=ft.FontWeight.W_400),
                                ft.Text("Talk to Yourself", size=28,
                                        weight=ft.FontWeight.BOLD, color=TEXT),
                            ],
                            spacing=3,
                        ),
                        padding=ft.padding.only(
                            left=24, top=54, right=24, bottom=28),
                    ),
                ],
            ),
        )

        section_label = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text("Conversations", size=13,
                            weight=ft.FontWeight.W_600, color=TEXT_SUB),
                    ft.Container(
                        content=ft.Text(
                            str(len(store)), size=11, color=ACCENT,
                            weight=ft.FontWeight.W_700),
                        bgcolor=ACCENT_BG,
                        border_radius=10,
                        border=ft.border.all(1, GB_CARD),
                        padding=ft.padding.symmetric(horizontal=9, vertical=3),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.padding.only(left=24, top=0, right=24, bottom=14),
        )

        # ── New conversation button ────────────
        new_btn = ft.Container(
            content=ft.Stack(
                controls=[
                    # Gradient fill
                    ft.Container(
                        gradient=ft.LinearGradient(
                            begin=ft.alignment.top_left,
                            end=ft.alignment.bottom_right,
                            colors=[ACCENT, ACCENT_DIM],
                        ),
                        border_radius=16,
                        padding=ft.padding.symmetric(vertical=15),
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.ADD_ROUNDED, color=BG, size=19),
                                ft.Text("New Conversation", size=14,
                                        weight=ft.FontWeight.W_600, color=BG),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=8,
                        ),
                        on_click=lambda e: open_new_convo_dialog(),
                        ink=True,
                    ),
                    # Top shine
                    ft.Container(
                        height=1, bgcolor=SHINE,
                        margin=ft.margin.only(left=1, right=1, top=1),
                        border_radius=ft.border_radius.only(
                            top_left=16, top_right=16),
                    ),
                ],
            ),
            padding=ft.padding.only(left=20, top=16, right=20, bottom=36),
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
        you_ref  = ft.Ref[ft.Container]()
        obs_ref  = ft.Ref[ft.Container]()
        list_ref = ft.Ref[ft.ListView]()
        txt_ref  = ft.Ref[ft.TextField]()

        def role_label():
            return ("Writing as You..." if active_role["v"] == "you"
                    else "Writing as Observer...")

        # ── Date separator ─────────────────────
        def date_sep():
            return ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(height=1, bgcolor=CARD_LT, expand=True,
                                     opacity=0.6),
                        ft.Container(
                            content=ft.Text(
                                today_label(), size=10,
                                color=TEXT_FAINT, weight=ft.FontWeight.W_500,
                            ),
                            padding=ft.padding.symmetric(
                                horizontal=12, vertical=5),
                            bgcolor=CARD,
                            border_radius=20,
                            border=ft.border.all(1, GB_INPUT),
                        ),
                        ft.Container(height=1, bgcolor=CARD_LT, expand=True,
                                     opacity=0.6),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                ),
                padding=ft.padding.symmetric(horizontal=16, vertical=12),
            )

        # ── Empty state ────────────────────────
        def empty_state():
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("✦", size=28, color=TEXT_FAINT),
                        ft.Text("Start writing", size=14, color=TEXT_FAINT,
                                weight=ft.FontWeight.W_500),
                        ft.Text(
                            "Choose a role below and\nwrite your first message.",
                            size=12, color=TEXT_FAINT,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                alignment=ft.alignment.center,
                padding=ft.padding.symmetric(vertical=70, horizontal=40),
            )

        # ── Role pills ─────────────────────────
        def pill(label, role, ref):
            is_active = active_role["v"] == role
            return ft.Container(
                ref=ref,
                content=ft.Text(label, size=12, weight=ft.FontWeight.W_500,
                                color=BG if is_active else TEXT_SUB),
                padding=ft.padding.symmetric(horizontal=18, vertical=8),
                gradient=ft.LinearGradient(
                    begin=ft.alignment.top_left,
                    end=ft.alignment.bottom_right,
                    colors=[ACCENT, ACCENT_DIM],
                ) if is_active else None,
                bgcolor=None if is_active else CARD_LT,
                border=ft.border.all(1, GB_CARD if not is_active else SHINE),
                border_radius=22,
                on_click=lambda e, r=role: switch_role(r),
                animate=ft.Animation(180, ft.AnimationCurve.EASE_IN_OUT),
                shadow=glass_shadow(8, -2, 3) if is_active else None,
            )

        def switch_role(role):
            active_role["v"] = role
            # You pill
            you_ref.current.gradient = (
                ft.LinearGradient(begin=ft.alignment.top_left,
                                  end=ft.alignment.bottom_right,
                                  colors=[ACCENT, ACCENT_DIM])
                if role == "you" else None
            )
            you_ref.current.bgcolor = None if role == "you" else CARD_LT
            you_ref.current.border = ft.border.all(
                1, SHINE if role == "you" else GB_CARD)
            you_ref.current.shadow = (
                glass_shadow(8, -2, 3) if role == "you" else None)
            you_ref.current.content.color = BG if role == "you" else TEXT_SUB
            # Observer pill
            obs_ref.current.gradient = (
                ft.LinearGradient(begin=ft.alignment.top_left,
                                  end=ft.alignment.bottom_right,
                                  colors=[ACCENT, ACCENT_DIM])
                if role == "obs" else None
            )
            obs_ref.current.bgcolor = None if role == "obs" else CARD_LT
            obs_ref.current.border = ft.border.all(
                1, SHINE if role == "obs" else GB_CARD)
            obs_ref.current.shadow = (
                glass_shadow(8, -2, 3) if role == "obs" else None)
            obs_ref.current.content.color = BG if role == "obs" else TEXT_SUB
            txt_ref.current.hint_text = role_label()
            txt_ref.current.focus()
            page.update()

        # ── Message bubble ─────────────────────
        def message_bubble(msg, show_label=True):
            is_me = msg["role"] == "you"

            bubble_inner = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(msg["text"], size=13.5, color=TEXT,
                                selectable=True),
                        ft.Text(
                            msg["time"], size=10, color=TEXT_SUB,
                            text_align=(ft.TextAlign.RIGHT if is_me
                                        else ft.TextAlign.LEFT),
                        ),
                    ],
                    spacing=6,
                ),
                padding=ft.padding.symmetric(horizontal=14, vertical=12),
                bgcolor=BUBBLE_ME if is_me else BUBBLE_OB,
                border_radius=ft.border_radius.only(
                    top_left=18, top_right=18,
                    bottom_left=4 if is_me else 18,
                    bottom_right=18 if is_me else 4,
                ),
                border=ft.border.all(1, GB_BUBBLE if is_me else GB_OBS),
                width=272,
            )

            bubble_with_shine = ft.Stack(
                controls=[
                    bubble_inner,
                    # Top-edge shine
                    ft.Container(
                        height=1,
                        bgcolor=SHINE if is_me else "#0AFFFFFF",
                        margin=ft.margin.only(left=1, right=1, top=1),
                        border_radius=ft.border_radius.only(
                            top_left=18, top_right=18),
                    ),
                ],
                width=272,
            )

            row_controls = [
                ft.GestureDetector(
                    content=bubble_with_shine,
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
                                size=10, weight=ft.FontWeight.W_600,
                                color=ACCENT if is_me else TEXT_FAINT,
                                opacity=0.8,
                            )
                        ],
                        alignment=(ft.MainAxisAlignment.END if is_me
                                   else ft.MainAxisAlignment.START),
                    )
                )
            col_controls.append(
                ft.Row(
                    controls=row_controls,
                    alignment=(ft.MainAxisAlignment.END if is_me
                               else ft.MainAxisAlignment.START),
                )
            )

            return ft.Container(
                content=ft.Column(controls=col_controls, spacing=4),
                padding=ft.padding.only(
                    left=16, right=16,
                    top=10 if show_label else 3,
                    bottom=3,
                ),
            )

        # ── Rebuild ────────────────────────────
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

        def delete_message(mid):
            convo["messages"] = [m for m in convo["messages"]
                                  if m["id"] != mid]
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
            db.insert_message(convo["id"], new_msg["id"],
                              new_msg["role"], new_msg["text"], new_msg["time"])

            if is_first:
                list_ref.current.controls = [
                    list_ref.current.controls[0],
                    message_bubble(new_msg, show_label),
                ]
            else:
                list_ref.current.controls.append(
                    message_bubble(new_msg, show_label))

            txt_ref.current.value = ""
            txt_ref.current.focus()
            page.update()

        # ── Build initial message list ─────────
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

        send_btn = ft.Stack(
            controls=[
                ft.Container(
                    gradient=ft.LinearGradient(
                        begin=ft.alignment.top_left,
                        end=ft.alignment.bottom_right,
                        colors=[ACCENT, ACCENT_DIM],
                    ),
                    width=42, height=42,
                    border_radius=13,
                    alignment=ft.alignment.center,
                    content=ft.Icon(ft.Icons.SEND_ROUNDED, color=BG, size=17),
                    on_click=send,
                    ink=True,
                    shadow=glass_shadow(10, -2, 3),
                ),
                ft.Container(
                    height=1, bgcolor=SHINE,
                    margin=ft.margin.only(left=1, right=1, top=1),
                    border_radius=ft.border_radius.only(
                        top_left=13, top_right=13),
                ),
            ],
            width=42, height=42,
        )

        input_wrapper = ft.Container(
            content=ft.Row(
                controls=[txt_input, send_btn],
                vertical_alignment=ft.CrossAxisAlignment.END,
                spacing=10,
            ),
            bgcolor=CARD,
            border_radius=18,
            border=ft.border.all(1, GB_INPUT),
            padding=ft.padding.only(left=16, top=10, right=10, bottom=10),
            shadow=glass_shadow(12, -2, 2, "#28000000"),
        )

        input_area = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            pill("You", "you", you_ref),
                            pill("Observer", "obs", obs_ref),
                            ft.Container(expand=True),
                            ft.Text("Hold to delete",
                                    size=10, color=TEXT_FAINT, opacity=0.7),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    input_wrapper,
                ],
                spacing=10,
            ),
            padding=ft.padding.only(left=16, top=14, right=16, bottom=34),
            bgcolor=SURFACE,
            border=ft.border.only(top=ft.BorderSide(1, "#1A4ECDC4")),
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
                modal=True, bgcolor=CARD,
                shape=ft.RoundedRectangleBorder(radius=24),
                title=ft.Text("Delete Conversation", color=TEXT, size=16,
                              weight=ft.FontWeight.W_600),
                content=ft.Text(
                    f'Delete "{convo["title"]}"?\nThis cannot be undone.',
                    color=TEXT_SUB, size=13,
                ),
                actions=[
                    ft.TextButton("Cancel",
                                  style=ft.ButtonStyle(color=TEXT_SUB),
                                  on_click=lambda e: close_dlg(dlg_ref[0])),
                    ft.TextButton("Delete",
                                  style=ft.ButtonStyle(color=DANGER),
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
                modal=True, bgcolor=CARD,
                shape=ft.RoundedRectangleBorder(radius=24),
                title=ft.Text("Clear Messages", color=TEXT, size=16,
                              weight=ft.FontWeight.W_600),
                content=ft.Text(
                    "Remove all messages in this conversation?",
                    color=TEXT_SUB, size=13,
                ),
                actions=[
                    ft.TextButton("Cancel",
                                  style=ft.ButtonStyle(color=TEXT_SUB),
                                  on_click=lambda e: close_dlg(dlg_ref[0])),
                    ft.TextButton("Clear",
                                  style=ft.ButtonStyle(color=DANGER),
                                  on_click=do_clear),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            page.open(dlg_ref[0])

        def close_dlg(dlg):
            dlg.open = False
            page.update()

        # ── Chat options bottom sheet ──────────
        def open_chat_menu(e=None):
            bs_ref = [None]

            def close_bs(action=None):
                bs_ref[0].open = False
                page.update()
                if action:
                    action()

            def menu_row(icon, label, color=TEXT, on_tap=None):
                return ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(icon, color=color, size=20),
                                width=40, height=40,
                                bgcolor=CARD_LT,
                                border_radius=12,
                                border=ft.border.all(1, GB_CARD),
                                alignment=ft.alignment.center,
                            ),
                            ft.Text(label, size=14,
                                    weight=ft.FontWeight.W_500, color=color),
                        ],
                        spacing=14,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.padding.symmetric(horizontal=20, vertical=14),
                    on_click=on_tap,
                    ink=True,
                    border_radius=14,
                )

            bs_ref[0] = ft.BottomSheet(
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            # Handle bar
                            ft.Container(
                                content=ft.Container(
                                    width=36, height=4,
                                    bgcolor=TEXT_FAINT,
                                    border_radius=2,
                                ),
                                alignment=ft.alignment.center,
                                padding=ft.padding.only(top=12, bottom=16),
                            ),
                            # Title
                            ft.Container(
                                content=ft.Text(
                                    cur["title"],
                                    size=13, color=TEXT_SUB,
                                    weight=ft.FontWeight.W_500,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                padding=ft.padding.only(
                                    left=20, bottom=10),
                            ),
                            # Divider
                            ft.Container(
                                height=1, bgcolor=CARD_LT,
                                margin=ft.margin.symmetric(horizontal=20),
                                opacity=0.6,
                            ),
                            ft.Container(height=4),
                            # Options
                            menu_row(
                                ft.Icons.DELETE_SWEEP_ROUNDED,
                                "Clear messages",
                                color=TEXT,
                                on_tap=lambda e: close_bs(confirm_clear),
                            ),
                            menu_row(
                                ft.Icons.DELETE_OUTLINE_ROUNDED,
                                "Delete conversation",
                                color=DANGER,
                                on_tap=lambda e: close_bs(confirm_delete_convo),
                            ),
                            ft.Container(height=24),
                        ],
                        spacing=0,
                        tight=True,
                    ),
                    bgcolor=CARD,
                    border_radius=ft.border_radius.only(
                        top_left=26, top_right=26),
                    border=ft.border.only(
                        top=ft.BorderSide(1, GB_CARD),
                        left=ft.BorderSide(1, GB_CARD),
                        right=ft.BorderSide(1, GB_CARD),
                    ),
                ),
                bgcolor=ft.Colors.TRANSPARENT,
            )
            page.open(bs_ref[0])

        # ── Top bar ────────────────────────────
        top_bar = ft.Container(
            content=ft.Stack(
                controls=[
                    ft.Row(
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED,
                                icon_color=TEXT,
                                icon_size=19,
                                on_click=lambda e: page.go("/"),
                                style=ft.ButtonStyle(
                                    padding=ft.padding.all(8)),
                            ),
                            ft.Container(
                                width=8, height=8,
                                bgcolor=convo["color"],
                                border_radius=4,
                                shadow=ft.BoxShadow(
                                    blur_radius=6, spread_radius=1,
                                    color=convo["color"] + "80",
                                    offset=ft.Offset(0, 0),
                                ),
                            ),
                            ft.Container(width=6),
                            ft.Text(cur["title"], size=16,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT, expand=True),
                            ft.IconButton(
                                icon=ft.Icons.MORE_VERT_ROUNDED,
                                icon_color=TEXT_SUB,
                                icon_size=22,
                                on_click=open_chat_menu,
                                style=ft.ButtonStyle(
                                    padding=ft.padding.all(8)),
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
            ),
            padding=ft.padding.only(left=10, top=46, right=12, bottom=10),
            bgcolor=SURFACE,
            border=ft.border.only(
                bottom=ft.BorderSide(1, "#14FFFFFF")),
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
            try:
                store.clear()
                store.extend(db.load_conversations(PALETTE))
            except Exception:
                pass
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
