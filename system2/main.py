import json
import math
import os
import re
from datetime import datetime

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

try:
    from PIL import Image

    PIL_AVAILABLE = True
except Exception:
    Image = None
    PIL_AVAILABLE = False


ICON_USER_PATH = "assets/icons/user.png"
ICON_TEAM_PATH = "assets/icons/users.png"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

APP_TITLE = "Campus Championship System"
DB_PATH = "db.json"
MAX_TEAMS = 4


# -------------------- THEME --------------------
THEME = {
    "bg": "#F5F5F7",
    "surface": "#FFFFFF",
    "field_bg": "#F8FAFC",
    "text": "#111827",
    "muted": "#6B7280",
    "border": "#E5E7EB",
    "border_2": "#D1D5DB",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_press": "#1E40AF",
    "focus": "#93C5FD",
    "danger": "#DC2626",
    "success": "#16A34A",
    "radius": 24,
    "radius_in": 14,
    "pad": 28,
    "h_input": 46,
    "h_btn": 46,
    "right_w": 360,
    "page_max_width": 1040,
    "page_min_width": 760,
    "outer_padding": 28,
    "outer_padding_compact": 16,
    "layout_breakpoint": 920,
    "section_spacing": 18,
    "card_inner_pad": 28,
    "input_height": 44,
    "button_height": 44,
    "row_gap": 10,
    "radius_sm": 12,
    "radius_md": 14,
    "radius_lg": 24,
    "radius_card": 16,
    "radius_panel": 18,
    "onboarding_w": 860,
    "onboarding_h": 560,
    "entry_flow_w": 620,
    "entry_flow_h": 540,
    "outer_pad": 28,
    "content_max_w": 1040,
    "card_pad": 28,
    "header_top": 26,
    "header_bottom": 18,
    "footer_top": 18,
    "footer_bottom": 26,
    "auth_h": 520,
}


# -------------------- DEFAULT EVENTS --------------------
DEFAULT_EVENTS = [
    {
        "id": "SP1",
        "title": "Football Shootout",
        "category": "Sports",
        "points": 500,
        "question": "How many players are on the field for one football (soccer) team?",
        "answer": "11",
        "answer_aliases": ["11 players", "eleven"],
    },
    {
        "id": "SP2",
        "title": "Basketball Free Throws",
        "category": "Sports",
        "points": 300,
        "question": "How many points is a free throw worth in basketball?",
        "answer": "1",
        "answer_aliases": ["one"],
    },
    {
        "id": "SP3",
        "title": "Table Tennis",
        "category": "Sports",
        "points": 250,
        "question": "In table tennis, what is the minimum number of points needed to win a game (usual rules)?",
        "answer": "11",
        "answer_aliases": ["eleven"],
    },
    {
        "id": "SP4",
        "title": "Sprint Challenge",
        "category": "Sports",
        "points": 450,
        "question": "True or False: In a standard sprint race, false starts can disqualify the athlete.",
        "answer": "true",
        "answer_aliases": ["t", "yes", "y", "1", "صح", "صحيح"],
    },
    {
        "id": "SP5",
        "title": "Chess Blitz",
        "category": "Sports",
        "points": 200,
        "question": "What is the term for a move that puts the opponent's king under direct attack?",
        "answer": "check",
        "answer_aliases": ["in check"],
    },
    {
        "id": "AC1",
        "title": "Math Quiz",
        "category": "Academic",
        "points": 600,
        "question": "What is 15 × 12?",
        "answer": "180",
        "answer_aliases": ["one hundred eighty"],
    },
    {
        "id": "AC2",
        "title": "Programming Challenge",
        "category": "Academic",
        "points": 1000,
        "question": "What is the output of this Python code?\nprint(2 ** 3)",
        "answer": "8",
        "answer_aliases": ["eight"],
    },
    {
        "id": "AC3",
        "title": "Debate",
        "category": "Academic",
        "points": 400,
        "question": "Complete the sentence: A good argument should be based on _____. (one word)",
        "answer": "evidence",
        "answer_aliases": [],
    },
    {
        "id": "AC4",
        "title": "Science Puzzle",
        "category": "Academic",
        "points": 550,
        "question": "What planet is known as the Red Planet?",
        "answer": "mars",
        "answer_aliases": ["planet mars"],
    },
    {
        "id": "AC5",
        "title": "English Spelling Bee",
        "category": "Academic",
        "points": 350,
        "question": "Spell the word meaning 'necessary'.",
        "answer": "necessary",
        "answer_aliases": [],
    },
]


# -------------------- HELPERS --------------------
def font(size=13, weight="normal"):
    return ctk.CTkFont(size=size, weight=weight)


def fmt_points(n: int) -> str:
    return f"{int(n):,}"


def normalize_user_id(value: str) -> str:
    raw = str(value or "").strip().upper()
    if not raw:
        return ""
    if raw.startswith("S") and raw[1:].isdigit():
        return raw[1:]
    return raw


def generate_allowed_ids():
    allowed = [{"id": "A0909", "role": "admin"}, {"id": "9999", "role": "admin"}]
    for i in range(1001, 1041):
        allowed.append({"id": str(i), "role": "student"})
    return allowed


def add_focus_ring(entry: ctk.CTkEntry):
    entry.configure(border_width=1, border_color=THEME["border"])

    def on_in(_e=None):
        entry.configure(border_color=THEME["focus"])

    def on_out(_e=None):
        entry.configure(border_color=THEME["border"])

    entry.bind("<FocusIn>", on_in)
    entry.bind("<FocusOut>", on_out)


def clear_children(*parents):
    for parent in parents:
        for child in parent.winfo_children():
            child.destroy()


def create_action_row(parent, row: int, columns: int, padx, pady):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.grid_columnconfigure(tuple(range(columns)), weight=1)
    frame.grid(row=row, column=0, sticky="ew", padx=padx, pady=pady)
    return frame


def grid_table_cell(parent, text: str, col: int, *, muted=False, bold=False, align="w", size=13):
    color = THEME["muted"] if muted else THEME["text"]
    weight = "bold" if bold else "normal"
    ctk.CTkLabel(
        parent,
        text=text,
        text_color=color,
        font=font(size, weight),
    ).grid(row=0, column=col, padx=12, pady=12, sticky=align)


def save_db(db: dict) -> None:
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def ensure_db():
    if not os.path.exists(DB_PATH):
        default = {
            "allowed_ids": generate_allowed_ids(),
            "events": DEFAULT_EVENTS,
            "participants": [],
            "contact_messages": []
        }
        save_db(default)

def add_contact_message(record: dict) -> None:
    db = load_db()
    if "contact_messages" not in db:
        db["contact_messages"] = []
    db["contact_messages"].append(record)
    save_db(db)

def load_db() -> dict:
    ensure_db()
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def ensure_events_schema():
    db = load_db()
    events = db.get("events", [])

    if not events:
        db["events"] = DEFAULT_EVENTS
        save_db(db)
        return

    default_by_id = {e["id"]: e for e in DEFAULT_EVENTS}
    changed = False

    for ev in events:
        eid = ev.get("id")

        if "question" not in ev or not str(ev.get("question", "")).strip():
            ev["question"] = default_by_id.get(eid, {}).get("question", "Question not set yet.")
            changed = True

        if "answer" not in ev or not str(ev.get("answer", "")).strip():
            ev["answer"] = default_by_id.get(eid, {}).get("answer", "")
            changed = True

        if "answer_aliases" not in ev or not isinstance(ev.get("answer_aliases"), list):
            ev["answer_aliases"] = default_by_id.get(eid, {}).get("answer_aliases", [])
            changed = True

        try:
            ev["points"] = int(ev.get("points", 0))
        except Exception:
            ev["points"] = 0
            changed = True

    if changed:
        db["events"] = events
        save_db(db)


def get_role_by_id(user_id: str):
    db = load_db()
    normalized_input = normalize_user_id(user_id)

    for rec in db.get("allowed_ids", []):
        rec_id = normalize_user_id(rec.get("id"))
        if rec_id == normalized_input:
            return rec.get("role")

    return None


def add_participant(record: dict) -> None:
    db = load_db()
    db["participants"].append(record)
    save_db(db)


def has_participated(user_id: str) -> bool:
    db = load_db()
    target = normalize_user_id(user_id)

    for rec in db.get("participants", []):
        sid = normalize_user_id(rec.get("student_id", ""))
        cid = normalize_user_id(rec.get("captain_id", ""))
        if sid == target or cid == target:
            return True

    return False


def count_registered_teams() -> int:
    db = load_db()
    participants = db.get("participants", [])
    return sum(1 for p in participants if p.get("type") == "team")


def norm_answer(s: str) -> str:
    s = (s or "").strip().lower()
    s = " ".join(s.split())
    return s


def _to_number(s: str):
    s = norm_answer(s).replace(",", "")
    try:
        return float(s)
    except Exception:
        return None


def _extract_first_number(s: str):
    txt = norm_answer(s).replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", txt)
    if not m:
        return None
    try:
        return float(m.group(0))
    except Exception:
        return None


def expected_answers(event: dict) -> list:
    raw = event.get("answer", "")
    aliases = event.get("answer_aliases", [])
    out = []

    if isinstance(raw, list):
        out.extend([norm_answer(x) for x in raw if str(x).strip()])
    else:
        for part in str(raw).split("|"):
            p = norm_answer(part)
            if p:
                out.append(p)

    if isinstance(aliases, list):
        out.extend([norm_answer(x) for x in aliases if str(x).strip()])

    seen = set()
    unique = []
    for x in out:
        if x and x not in seen:
            seen.add(x)
            unique.append(x)

    return unique


def is_answer_correct(given: str, expected_list: list) -> bool:
    g = norm_answer(given)
    if not g or not expected_list:
        return False

    if g in expected_list:
        return True

    bool_map = {
        "true": True,
        "t": True,
        "yes": True,
        "y": True,
        "1": True,
        "صح": True,
        "صحيح": True,
        "false": False,
        "f": False,
        "no": False,
        "n": False,
        "0": False,
        "خطأ": False,
        "غلط": False,
    }

    if g in bool_map:
        gv = bool_map[g]
        for e in expected_list:
            if e in bool_map and bool_map[e] == gv:
                return True

    gn = _to_number(g)
    if gn is not None:
        for e in expected_list:
            en = _to_number(e)
            if en is not None and abs(gn - en) < 1e-9:
                return True

    gn2 = _extract_first_number(g)
    if gn2 is not None:
        for e in expected_list:
            en2 = _extract_first_number(e)
            if en2 is not None and abs(gn2 - en2) < 1e-9:
                return True

    return False


# -------------------- REUSABLE UI COMPONENTS --------------------
class Surface(ctk.CTkFrame):
    def __init__(self, parent, radius=None, border=True):
        super().__init__(
            parent,
            fg_color=THEME["surface"],
            corner_radius=THEME["radius_lg"] if radius is None else radius,
            border_width=(1 if border else 0),
            border_color=THEME["border"],
        )


class InfoLabel(ctk.CTkLabel):
    def __init__(self, parent, text="", bold=False, color=None, size=13, **kwargs):
        super().__init__(
            parent,
            text=text,
            text_color=(color or THEME["muted"]),
            font=font(size, "bold" if bold else "normal"),
            **kwargs,
        )


class ContentCard(Surface):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, radius=THEME["radius_card"], border=True, **kwargs)


class DotsIndicator(ctk.CTkFrame):
    def __init__(self, parent, total_dots=3, active_index=0, dot_size=9):
        super().__init__(parent, fg_color="transparent")
        self.total_dots = total_dots
        self.active_index = active_index
        self.dot_size = dot_size
        self.build()

    def set_active(self, active_index: int):
        self.active_index = active_index
        self.build()

    def build(self):
        clear_children(self)
        for i in range(self.total_dots):
            dot = ctk.CTkFrame(
                self,
                width=self.dot_size,
                height=self.dot_size,
                corner_radius=999,
                fg_color=(THEME["primary"] if i == self.active_index else THEME["border"]),
            )
            dot.grid(row=0, column=i, padx=5)
            dot.grid_propagate(False)


class EntryFlowCard(ContentCard):
    def __init__(self, parent, title: str, subtitle: str = "", active_step: int = 0):
        super().__init__(parent)
        self.configure(width=THEME["entry_flow_w"], height=THEME["entry_flow_h"])
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = PageHeader(
            self,
            title,
            subtitle,
            title_size=26,
            subtitle_pady=(6, 0),
        )
        self.header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(THEME["card_inner_pad"], 16),
        )

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=1, column=0, sticky="nsew", padx=THEME["card_inner_pad"])
        self.body.grid_columnconfigure(0, weight=1)

        self.dots = DotsIndicator(self, total_dots=3, active_index=active_step)
        self.dots.grid(row=2, column=0, pady=(12, 12))

        self.actions = ctk.CTkFrame(self, fg_color="transparent")
        self.actions.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(0, THEME["card_inner_pad"]),
        )
        self.actions.grid_columnconfigure(0, weight=1)

    def set_subtitle(self, text: str):
        self.header.set_subtitle(text)


class PrimaryButton(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            height=THEME["button_height"],
            corner_radius=THEME["radius_md"],
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            **kwargs,
        )


class SecondaryButton(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            height=THEME["button_height"],
            corner_radius=THEME["radius_md"],
            fg_color="transparent",
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["text"],
            hover_color="#EEF2FF",
            **kwargs,
        )


class PageHeader(ctk.CTkFrame):
    def __init__(self, parent, title: str, subtitle: str = "", title_size: int = 24, subtitle_pady=(6, 0)):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.subtitle_pady = subtitle_pady

        self.title_lbl = ctk.CTkLabel(
            self,
            text=title,
            text_color=THEME["text"],
            font=font(title_size, "bold"),
        )
        self.title_lbl.grid(row=0, column=0, sticky="w")

        self.subtitle_lbl = InfoLabel(self, text=subtitle)
        if subtitle:
            self.subtitle_lbl.grid(row=1, column=0, sticky="w", pady=self.subtitle_pady)

    def set_subtitle(self, text: str):
        self.subtitle_lbl.configure(text=text)
        if text and not self.subtitle_lbl.winfo_manager():
            self.subtitle_lbl.grid(row=1, column=0, sticky="w", pady=self.subtitle_pady)
        if not text and self.subtitle_lbl.winfo_manager():
            self.subtitle_lbl.grid_forget()


class EventItemCard(ContentCard):
    def __init__(self, parent, title: str, points: int, var: tk.BooleanVar, on_toggle):
        super().__init__(parent)
        self._var = var

        self.grid(sticky="ew", padx=8, pady=6)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0)

        self.chk = ctk.CTkCheckBox(
            self,
            text="",
            variable=var,
            command=on_toggle,
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            border_color=THEME["border_2"],
            width=22,
            height=22,
        )
        self.chk.grid(row=0, column=0, rowspan=2, padx=(14, 12), pady=16, sticky="n")

        ctk.CTkLabel(
            self,
            text=title,
            text_color=THEME["text"],
            font=font(16, "bold"),
        ).grid(row=0, column=1, sticky="w", padx=(0, 10), pady=(14, 4))

        self.points_badge = ctk.CTkLabel(
            self,
            text=f"{fmt_points(points)} pts",
            text_color="white",
            fg_color=THEME["primary"],
            corner_radius=999,
            font=font(12, "bold"),
            padx=12,
            pady=4,
        )
        self.points_badge.grid(row=0, column=2, sticky="e", padx=(8, 14), pady=(12, 4))

        InfoLabel(
            self,
            text="1 question • 1 attempt only • Wrong answer = 0 points",
            size=12,
            justify="left",
        ).grid(row=1, column=1, columnspan=2, sticky="w", padx=(0, 14), pady=(0, 14))

        self._sync_state()
        var.trace_add("write", lambda *_: self._sync_state())

    def _sync_state(self):
        selected = bool(self._var.get())

        if selected:
            self.configure(border_color=THEME["primary"], fg_color="#F0F6FF")
        else:
            self.configure(border_color=THEME["border"], fg_color=THEME["surface"])


class TableRowCard(ContentCard):
    def __init__(self, parent):
        super().__init__(parent)
        self.grid(sticky="ew", padx=10, pady=6)
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)


class PageShell(ctk.CTkFrame):
    def __init__(self, parent, max_width=None, card=True):
        super().__init__(parent, fg_color=THEME["bg"])
        self.max_width = max_width or THEME["page_max_width"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.outer = ctk.CTkFrame(self, fg_color="transparent")
        self.outer.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=THEME["outer_padding"],
            pady=THEME["outer_padding"],
        )
        self.outer.grid_columnconfigure(0, weight=1)
        self.outer.grid_rowconfigure(0, weight=1)

        self.center = ctk.CTkFrame(self.outer, fg_color="transparent")
        self.center.grid(row=0, column=0, sticky="nsew")
        self.center.grid_columnconfigure(0, weight=1)
        self.center.grid_rowconfigure(0, weight=1)

        self.main = Surface(self.center) if card else ctk.CTkFrame(self.center, fg_color="transparent")
        self.main.grid(row=0, column=0, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)

        self.outer.bind("<Configure>", self._on_outer_resize)
        self.after(0, self._sync_center_width)

    def _on_outer_resize(self, _event):
        self._sync_center_width()

    def _sync_center_width(self):
        available = self.outer.winfo_width()
        if available <= 2:
            return

        dynamic_pad = THEME["outer_padding"] if available >= 980 else THEME["outer_padding_compact"]
        self.outer.grid_configure(padx=dynamic_pad, pady=dynamic_pad)

        target_w = min(self.max_width, available)
        target_w = max(min(available, THEME["page_min_width"]), target_w)
        self.center.configure(width=target_w)


class StepIndicator(ctk.CTkFrame):
    def __init__(self, parent, steps, active_index=0):
        super().__init__(parent, fg_color="transparent")
        self.steps = steps
        self.active_index = active_index
        self.build()

    def build(self):
        for child in self.winfo_children():
            child.destroy()

        for i, name in enumerate(self.steps):
            is_done_or_active = i <= self.active_index
            node_color = THEME["primary"] if is_done_or_active else THEME["border"]
            text_color = THEME["text"] if is_done_or_active else THEME["muted"]
            text_weight = "bold" if i == self.active_index else "normal"

            node_wrap = ctk.CTkFrame(self, fg_color="transparent")
            node_wrap.grid(row=0, column=i * 2, sticky="w")

            circle = ctk.CTkFrame(
                node_wrap,
                width=10,
                height=10,
                corner_radius=999,
                fg_color=node_color,
                border_width=1,
                border_color=node_color,
            )
            circle.pack(side="left", padx=(0, 6))
            circle.grid_propagate(False)

            ctk.CTkLabel(
                node_wrap,
                text=name,
                text_color=text_color,
                font=font(12, text_weight),
            ).pack(side="left")

            if i < len(self.steps) - 1:
                line_color = THEME["primary"] if i < self.active_index else THEME["border"]
                connector = ctk.CTkFrame(
                    self,
                    width=32,
                    height=2,
                    corner_radius=2,
                    fg_color=line_color,
                )
                connector.grid(row=0, column=i * 2 + 1, padx=8)
                connector.grid_propagate(False)


# -------------------- APP --------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1150x680")
        self.minsize(980, 600)
        self.configure(fg_color=THEME["bg"])

        self.session = {
            "student_id": "",
            "student_name": "",
            "role": "",
            "mode": "",
            "team_name": "",
            "team_members": [],
            "selected_event_ids": [],
            "event_results": {},
            "total_points": 0,
            "last_saved_record": None,
        }

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.container = ctk.CTkFrame(self, fg_color=THEME["bg"])
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.screens = {
            "login": LoginScreen(self.container, self),
            "instructions": InstructionsScreen(self.container, self),
            "type": TypeScreen(self.container, self),
            "team_details": TeamDetailsScreen(self.container, self),
            "events": EventsSelectionScreen(self.container, self),
            "answer": AnswerScreen(self.container, self),
            "result": ResultScreen(self.container, self),
            "admin": AdminDashboardScreen(self.container, self),
            "participants_details": ParticipantsDetailsScreen(self.container, self),
             "contact": ContactUsScreen(self.container, self),
        }

        for screen in self.screens.values():
            screen.grid(row=0, column=0, sticky="nsew")

        self.show("login")

    def show(self, name: str):
        if name == "admin" and self.session.get("role") != "admin":
            name = "result" if self.session.get("last_saved_record") else "login"

        screen = self.screens[name]
        screen.tkraise()

        if hasattr(screen, "on_show"):
            screen.on_show()

    def reset_student_flow_state(self):
        self.session["mode"] = ""
        self.session["team_name"] = ""
        self.session["team_members"] = []
        self.session["selected_event_ids"] = []
        self.session["event_results"] = {}
        self.session["total_points"] = 0
        self.session["last_saved_record"] = None


# -------------------- LOGIN --------------------
class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=False)
        page.grid(row=0, column=0, sticky="nsew")
        page.main.grid_rowconfigure(0, weight=1)
        page.main.grid_columnconfigure(0, weight=1)

        self.entry_card = EntryFlowCard(
            page.main,
            title="Sign in",
            subtitle="Use your ID and full name to continue.",
            active_step=0,
        )
        self.entry_card.grid(row=0, column=0)

        body = self.entry_card.body

        InfoLabel(body, text="ID", bold=True, size=12).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.id_entry = ctk.CTkEntry(
            body,
            placeholder_text="e.g. 1001",
            height=THEME["input_height"],
            corner_radius=THEME["radius_in"],
            fg_color=THEME["field_bg"],
            text_color=THEME["text"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.id_entry.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        add_focus_ring(self.id_entry)

        InfoLabel(body, text="Full Name", bold=True, size=12).grid(row=2, column=0, sticky="w", pady=(0, 6))

        self.name_entry = ctk.CTkEntry(
            body,
            placeholder_text="e.g. Tala Mashaal",
            height=THEME["input_height"],
            corner_radius=THEME["radius_in"],
            fg_color=THEME["field_bg"],
            text_color=THEME["text"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.name_entry.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        add_focus_ring(self.name_entry)

        self.error = InfoLabel(body, text="", color=THEME["danger"], bold=True, size=12)
        self.error.grid(row=4, column=0, sticky="w", pady=(2, 8))

        InfoLabel(
            body,
            text="Students → Events   •   Admin → Dashboard",
            bold=True,
            size=12,
        ).grid(row=5, column=0, sticky="w", pady=(10, 0))

        self.entry_card.actions.grid_columnconfigure((0, 1), weight=1)

        SecondaryButton(
            self.entry_card.actions,
            text="Contact Us",
            command=lambda: self.app.show("contact"),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.cont_btn = PrimaryButton(
            self.entry_card.actions,
            text="Continue",
            command=self.on_continue,
        )
        self.cont_btn.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        self.id_entry.bind("<Return>", lambda _e: self.on_continue())
        self.name_entry.bind("<Return>", lambda _e: self.on_continue())

    def on_show(self):
        self.error.configure(text="")
        self.id_entry.delete(0, "end")
        self.name_entry.delete(0, "end")

    def on_continue(self):
        sid = self.id_entry.get().strip()
        name = self.name_entry.get().strip()

        if not sid or not name:
            self.error.configure(text="Please enter both ID and Full Name.")
            return

        normalized_sid = normalize_user_id(sid)
        role = get_role_by_id(normalized_sid)

        if role is None:
            self.error.configure(text="This ID is not allowed. Please check with the organizer.")
            return

        if role == "student" and has_participated(normalized_sid):
            self.error.configure(text="This ID has already participated. You cannot submit twice.")
            return

        self.error.configure(text="")
        self.app.session["student_id"] = normalized_sid
        self.app.session["student_name"] = name
        self.app.session["role"] = role
        self.app.reset_student_flow_state()
        self.app.show("instructions" if role == "student" else "admin")


# -------------------- INSTRUCTIONS --------------------
class InstructionsScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=False)
        page.grid(row=0, column=0, sticky="nsew")
        page.main.grid_rowconfigure(0, weight=1)
        page.main.grid_columnconfigure(0, weight=1)

        self.entry_card = EntryFlowCard(
            page.main,
            title="Competition Instructions",
            subtitle="Please read before continuing.",
            active_step=1,
        )
        self.entry_card.grid(row=0, column=0)

        body = self.entry_card.body

        lines = [
            "You can participate individually or as a team.",
            "You can choose from 1 to 5 events.",
            "Each event contains one question only.",
            "You have one attempt per question.",
            "Wrong answer gives 0 points.",
            "Once you confirm your events, you cannot go back or change them.",
        ]

        for i, txt in enumerate(lines):
            InfoLabel(body, text=f"• {txt}", size=13).grid(row=i, column=0, sticky="w", pady=(0, 9))

        self.entry_card.actions.grid_columnconfigure((0, 1), weight=1)

        SecondaryButton(
            self.entry_card.actions,
            text="Back",
            command=lambda: self.app.show("login"),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        PrimaryButton(
            self.entry_card.actions,
            text="Continue",
            command=lambda: self.app.show("type"),
        ).grid(row=0, column=1, sticky="ew", padx=(10, 0))


# -------------------- TYPE SCREEN --------------------
class TypeScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=False)
        page.grid(row=0, column=0, sticky="nsew")
        page.main.grid_rowconfigure(0, weight=1)
        page.main.grid_columnconfigure(0, weight=1)

        self.entry_card = EntryFlowCard(
            page.main,
            title="Choose Participation Type",
            subtitle="",
            active_step=2,
        )
        self.entry_card.grid(row=0, column=0)

        self.wrap = self.entry_card.body
        self.wrap.grid_columnconfigure((0, 1), weight=1)
        self.is_compact = False

        self.ind_card = self._build_choice_card(
            self.wrap,
            title="Individual",
            subtitle="",
            icon_path=ICON_USER_PATH,
            action_text="Continue as Individual",
            command=lambda: self.choose("individual"),
        )
        self.ind_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)

        self.team_card = self._build_choice_card(
            self.wrap,
            title="Team",
            subtitle="",
            icon_path=ICON_TEAM_PATH,
            action_text="Continue as Team",
            command=lambda: self.choose("team"),
        )
        self.team_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)

        self.logout_btn = SecondaryButton(
            self.entry_card.actions,
            text="Back",
            command=self.on_logout,
        )
        self.logout_btn.grid(row=0, column=0, sticky="w")

        self.wrap.bind("<Configure>", self._on_wrap_resize)
        self.after(0, self._on_wrap_resize)

    def on_show(self):
        s = self.app.session
        self.entry_card.set_subtitle(f"Signed in as: {s['student_name']} • ID: {s['student_id']}")

    def _build_choice_card(self, parent, title, subtitle, icon_path, action_text, command):
        card = ContentCard(parent)
        card.configure(height=240)
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            text_color=THEME["text"],
            font=font(22, "bold"),
        ).grid(row=0, column=0, pady=(28, 10))

        icon_img = None
        if PIL_AVAILABLE and os.path.exists(icon_path):
            try:
                img = Image.open(icon_path)
                icon_img = ctk.CTkImage(light_image=img, dark_image=img, size=(48, 48))
            except Exception:
                icon_img = None

        icon_label = ctk.CTkLabel(card, image=icon_img, text="")
        icon_label.image = icon_img
        icon_label.grid(row=1, column=0, pady=(0, 20))

        PrimaryButton(
            card,
            text=action_text,
            command=command,
        ).grid(row=2, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 22))

        return card

    def _on_wrap_resize(self, _event=None):
        width = self.wrap.winfo_width()
        if width <= 2:
            return

        compact = width < 560
        if compact == self.is_compact:
            return

        self.is_compact = compact

        if compact:
            self.wrap.grid_columnconfigure(1, weight=0)
            self.ind_card.grid_configure(row=0, column=0, padx=0, pady=(0, 10))
            self.team_card.grid_configure(row=1, column=0, padx=0, pady=(0, 0))
        else:
            self.wrap.grid_columnconfigure(1, weight=1)
            self.ind_card.grid_configure(row=0, column=0, padx=(0, 10), pady=0)
            self.team_card.grid_configure(row=0, column=1, padx=(10, 0), pady=0)

    def choose(self, mode: str):
        if mode == "team" and count_registered_teams() >= MAX_TEAMS:
            messagebox.showwarning(
                "Teams Full",
                f"Team registration is full. Only {MAX_TEAMS} teams are allowed.",
            )
            return

        self.app.session["mode"] = mode
        self.app.session["event_results"] = {}
        self.app.session["selected_event_ids"] = []
        self.app.session["total_points"] = 0
        self.app.session["last_saved_record"] = None
        self.app.show("events" if mode == "individual" else "team_details")

    def on_logout(self):
        if self.app.session.get("event_results"):
            messagebox.showerror("Locked", "You already started answering. You cannot log out.")
            return
        self.app.show("login")


# -------------------- TEAM DETAILS --------------------
class TeamDetailsScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=True)
        page.grid(row=0, column=0, sticky="nsew")

        wrap = page.main
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(1, weight=1)

        PageHeader(
            wrap,
            "Team Details",
            "Enter team name and 5 members.",
            subtitle_pady=(6, THEME["row_gap"]),
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(THEME["header_top"], THEME["header_bottom"]),
        )

        form_shell = ContentCard(wrap)
        form_shell.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=THEME["card_inner_pad"],
            pady=(0, 8),
        )
        form_shell.grid_columnconfigure(0, weight=1)
        form_shell.grid_rowconfigure(0, weight=1)

        self.form = ctk.CTkScrollableFrame(form_shell, fg_color="transparent")
        self.form.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.form.grid_columnconfigure(0, weight=1)

        field_gap = 8
        small_input_h = 38

        InfoLabel(self.form, text="Team Name", bold=True, size=12).grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.team_entry = ctk.CTkEntry(
            self.form,
            placeholder_text="Team Name",
            height=small_input_h,
            corner_radius=THEME["radius_md"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.team_entry.grid(row=1, column=0, sticky="ew", pady=(0, field_gap))
        add_focus_ring(self.team_entry)

        self.member_entries = []
        for i in range(5):
            row_base = 2 + (i * 2)

            InfoLabel(self.form, text=f"Member {i + 1}", bold=True, size=12).grid(
                row=row_base,
                column=0,
                sticky="w",
                pady=(0, 6),
            )

            entry = ctk.CTkEntry(
                self.form,
                placeholder_text=f"Member {i + 1} Full Name",
                height=small_input_h,
                corner_radius=THEME["radius_md"],
                fg_color=THEME["field_bg"],
                border_width=1,
                border_color=THEME["border"],
            )
            entry.grid(row=row_base + 1, column=0, sticky="ew", pady=(0, field_gap))
            add_focus_ring(entry)
            self.member_entries.append(entry)

        self.error = InfoLabel(wrap, text="", color=THEME["danger"], bold=True, size=12)
        self.error.grid(row=2, column=0, sticky="w", padx=THEME["card_inner_pad"], pady=(4, 0))

        btn_row = create_action_row(
            wrap,
            row=3,
            columns=2,
            padx=THEME["card_inner_pad"],
            pady=(THEME["footer_top"], THEME["footer_bottom"]),
        )

        SecondaryButton(btn_row, text="Back", command=self.on_back).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10),
        )

        PrimaryButton(btn_row, text="Continue to Events", command=self.on_continue).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(10, 0),
        )

    def on_show(self):
        self.error.configure(text="")
        self.team_entry.delete(0, "end")
        for entry in self.member_entries:
            entry.delete(0, "end")

    def on_continue(self):
        team_name = self.team_entry.get().strip()
        members = [entry.get().strip() for entry in self.member_entries]

        if not team_name:
            self.error.configure(text="Please enter a team name.")
            return

        if any(not m for m in members):
            self.error.configure(text="Please enter all 5 member names.")
            return

        self.error.configure(text="")
        self.app.session["team_name"] = team_name
        self.app.session["team_members"] = members
        self.app.show("events")

    def on_back(self):
        if self.app.session.get("event_results"):
            messagebox.showerror("Locked", "You already started answering. You cannot go back.")
            return
        self.app.show("type")


# -------------------- EVENTS SELECTION --------------------
class EventsSelectionScreen(ctk.CTkFrame):
    MAX_EVENTS = 5

    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.vars = {}
        self.points_map = {}
        self.checkboxes = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=True)
        page.grid(row=0, column=0, sticky="nsew")

        wrap = page.main
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(3, weight=1)

        self.header = PageHeader(wrap, "Select Events (Choose 1–5)", subtitle_pady=(6, THEME["row_gap"]))
        self.header.grid(row=0, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(THEME["header_top"], 6))
        self.info_lbl = self.header.subtitle_lbl

        top_row = ContentCard(wrap)
        top_row.grid(row=1, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 8))
        top_row.grid_columnconfigure(0, weight=1)

        self.counter_lbl = ctk.CTkLabel(
            top_row,
            text="Selected: 0 / 5",
            text_color=THEME["muted"],
            font=font(13, "bold"),
        )
        self.counter_lbl.grid(row=0, column=0, sticky="w", padx=14, pady=(10, 10))

        self.stepper = StepIndicator(top_row, ["Select", "Answer", "Result"], active_index=0)
        self.stepper.grid(row=0, column=1, sticky="e", padx=14, pady=(10, 10))

        self.lock_lbl = InfoLabel(wrap, text="", bold=True, size=12)
        self.lock_lbl.grid(row=2, column=0, sticky="w", padx=THEME["card_inner_pad"], pady=(0, 8))

        list_shell = ContentCard(wrap)
        list_shell.grid(row=3, column=0, sticky="nsew", padx=THEME["card_inner_pad"], pady=(0, THEME["row_gap"]))
        list_shell.grid_columnconfigure(0, weight=1)
        list_shell.grid_rowconfigure(0, weight=1)

        self.scroll = ctk.CTkScrollableFrame(list_shell, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.scroll.grid_columnconfigure(0, weight=1)

        self.error = InfoLabel(wrap, text="", color=THEME["danger"], bold=True, size=12)
        self.error.grid(row=4, column=0, sticky="w", padx=THEME["card_inner_pad"], pady=(4, 0))

        btn_row = create_action_row(
            wrap,
            row=5,
            columns=2,
            padx=THEME["card_inner_pad"],
            pady=(THEME["footer_top"], THEME["footer_bottom"]),
        )

        SecondaryButton(btn_row, text="Back", command=self.on_back).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10),
        )

        self.next_btn = PrimaryButton(btn_row, text="Next to Questions", command=self.on_next)
        self.next_btn.grid(row=0, column=1, sticky="ew", padx=(10, 0))

    def on_show(self):
        self.vars = {}
        self.points_map = {}
        self.checkboxes = {}
        self.error.configure(text="")
        self.lock_lbl.configure(text="")

        s = self.app.session
        is_locked = bool(s.get("event_results"))

        if s["mode"] == "individual":
            self.info_lbl.configure(text=f"Mode: Individual • {s['student_name']} (ID: {s['student_id']})")
        else:
            self.info_lbl.configure(text=f"Mode: Team • {s['team_name']}")

        clear_children(self.scroll)

        db = load_db()
        events = db.get("events", [])
        sports = [e for e in events if e.get("category") == "Sports"]
        academic = [e for e in events if e.get("category") == "Academic"]

        self._section("Sports Events", sports)
        self._section("Academic Events", academic)

        if is_locked:
            self.lock_lbl.configure(text="Selection is locked because you started answering.")
            self.next_btn.configure(state="disabled")
            for cb in self.checkboxes.values():
                cb.configure(state="disabled")
        else:
            self.next_btn.configure(state="normal")

        self._update_counter()

    def _section(self, title: str, events: list):
        section_card = ContentCard(self.scroll)
        section_card.grid(sticky="ew", padx=8, pady=(10, 6))
        section_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            section_card,
            text=title,
            text_color=THEME["text"],
            font=font(16, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 6))

        InfoLabel(
            section_card,
            text=f"{len(events)} available events",
            size=12,
            color=THEME["muted"],
        ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 8))

        divider = ctk.CTkFrame(
            section_card,
            height=1,
            fg_color=THEME["border"],
            corner_radius=1,
        )
        divider.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))

        inner = ctk.CTkFrame(section_card, fg_color="transparent")
        inner.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 10))
        inner.grid_columnconfigure(0, weight=1)

        for ev in events:
            self._event_row_in_parent(inner, ev)

    def _event_row_in_parent(self, parent, ev: dict):
        s = self.app.session
        ev_id = ev.get("id", "")
        title = ev.get("title", "")
        points = int(ev.get("points", 0))
        self.points_map[ev_id] = points

        pre_selected = ev_id in s.get("selected_event_ids", [])
        var = tk.BooleanVar(value=pre_selected)
        self.vars[ev_id] = var

        row = EventItemCard(
            parent,
            title=title,
            points=points,
            var=var,
            on_toggle=lambda: self._on_toggle(ev_id),
        )
        self.checkboxes[ev_id] = row.chk

        if ev_id in s.get("event_results", {}):
            result = s["event_results"][ev_id]
            correct = bool(result.get("correct", False))

            ctk.CTkLabel(
                row,
                text=("Already answered ✅" if correct else "Already answered ❌"),
                text_color=(THEME["success"] if correct else THEME["danger"]),
                font=font(12, "bold"),
            ).grid(row=2, column=1, columnspan=2, sticky="w", padx=(0, 10), pady=(0, 14))

            row.chk.configure(state="disabled")
            var.set(True)

    def _selected_ids(self):
        return [eid for eid, v in self.vars.items() if v.get()]

    def _on_toggle(self, event_id: str):
        s = self.app.session

        if s.get("event_results"):
            self.vars[event_id].set(event_id in s.get("selected_event_ids", []))
            self.error.configure(text="Selection is locked because you started answering.")
            self._update_counter()
            return

        selected = self._selected_ids()
        if len(selected) > self.MAX_EVENTS:
            self.vars[event_id].set(False)
            self.error.configure(text="You can select up to 5 events only.")
        else:
            self.error.configure(text="")

        self._update_counter()

    def _update_counter(self):
        if self.app.session.get("event_results"):
            n = len(self.app.session.get("selected_event_ids", []))
        else:
            n = len(self._selected_ids())

        self.counter_lbl.configure(text=f"Selected: {n} / {self.MAX_EVENTS}")

    def on_back(self):
        if self.app.session.get("event_results"):
            self.error.configure(text="You already started answering. You cannot go back.")
            return

        self.app.show("team_details" if self.app.session["mode"] == "team" else "type")

    def on_next(self):
        s = self.app.session

        if s.get("event_results"):
            self.error.configure(text="Selection is locked because you started answering.")
            return

        selected = self._selected_ids()

        if len(selected) < 1:
            self.error.configure(text="Please select at least 1 event.")
            return

        if len(selected) > self.MAX_EVENTS:
            self.error.configure(text="You can select up to 5 events only.")
            return

        s["selected_event_ids"] = selected
        s["event_results"] = {}
        s["total_points"] = 0
        s["last_saved_record"] = None
        self.error.configure(text="")
        self.app.show("answer")


# -------------------- ANSWER SCREEN --------------------
class AnswerScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app
        self.current_index = 0
        self.event_order = []
        self.event_map = {}
        self._transition_job = None
        self._is_submitting = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=True)
        page.grid(row=0, column=0, sticky="nsew")

        wrap = page.main
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(2, weight=1)

        self.header = PageHeader(wrap, "Answer Questions", subtitle_pady=(6, 8))
        self.header.grid(row=0, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(THEME["header_top"], 10))
        self.meta_lbl = self.header.subtitle_lbl

        top_row = ContentCard(wrap)
        top_row.grid(row=1, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 10))
        top_row.grid_columnconfigure(0, weight=1)

        self.progress_lbl = ctk.CTkLabel(
            top_row,
            text="",
            text_color=THEME["muted"],
            font=font(13, "bold"),
        )
        self.progress_lbl.grid(row=0, column=0, sticky="w", padx=14, pady=(10, 10))

        self.stepper = StepIndicator(top_row, ["Select", "Answer", "Result"], active_index=1)
        self.stepper.grid(row=0, column=1, sticky="e", padx=14, pady=(10, 10))

        self.question_card = ContentCard(wrap)
        self.question_card.grid(row=2, column=0, sticky="nsew", padx=THEME["card_inner_pad"], pady=(0, 12))
        self.question_card.grid_columnconfigure(0, weight=1)
        self.question_card.grid_rowconfigure(1, weight=1)

        self.card_header = ctk.CTkLabel(
            self.question_card,
            text="",
            text_color=THEME["text"],
            font=font(16, "bold"),
        )
        self.card_header.grid(row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        self.question_box = ctk.CTkTextbox(
            self.question_card,
            height=240,
            fg_color="#FBFCFE",
            border_width=1,
            border_color=THEME["border_2"],
            text_color=THEME["text"],
            corner_radius=THEME["radius_md"],
            font=font(14),
        )
        self.question_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.question_box.configure(state="disabled")

        InfoLabel(wrap, text="Your Answer", bold=True, size=12).grid(
            row=3,
            column=0,
            sticky="w",
            padx=THEME["card_inner_pad"],
            pady=(0, 6),
        )

        self.answer_entry = ctk.CTkEntry(
            wrap,
            placeholder_text="Type your answer here (one attempt)",
            height=THEME["input_height"],
            corner_radius=THEME["radius_sm"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border_2"],
        )
        self.answer_entry.grid(row=4, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 10))
        add_focus_ring(self.answer_entry)

        self.error_lbl = InfoLabel(wrap, text="", color=THEME["danger"], bold=True, size=12)
        self.error_lbl.grid(row=5, column=0, sticky="w", padx=THEME["card_inner_pad"], pady=(0, 8))

        btn_row = create_action_row(
            wrap,
            row=6,
            columns=1,
            padx=THEME["card_inner_pad"],
            pady=(10, THEME["footer_bottom"]),
        )

        self.submit_btn = PrimaryButton(btn_row, text="Submit Answer", command=self.submit_answer)
        self.submit_btn.grid(row=0, column=0, sticky="ew")

        self.answer_entry.bind("<Return>", lambda _e: self.submit_answer())

    def on_show(self):
        s = self.app.session

        if self._transition_job is not None:
            try:
                self.after_cancel(self._transition_job)
            except Exception:
                pass
            self._transition_job = None

        self._is_submitting = False
        self.event_order = list(s.get("selected_event_ids", []))
        self.current_index = 0

        self.error_lbl.configure(text="", text_color=THEME["danger"])
        self.answer_entry.configure(state="normal")
        self.submit_btn.configure(state="normal")
        self.answer_entry.delete(0, "end")

        db = load_db()
        self.event_map = {e.get("id"): e for e in db.get("events", [])}

        who = (
            f"Mode: Individual • {s['student_name']} (ID: {s['student_id']})"
            if s.get("mode") == "individual"
            else f"Mode: Team • {s['team_name']}"
        )
        self.meta_lbl.configure(text=who)

        if not self.event_order:
            self.app.show("events")
            return

        self._show_current_event()

    def _show_current_event(self):
        if self.current_index >= len(self.event_order):
            return

        total = len(self.event_order)
        event_id = self.event_order[self.current_index]
        ev = self.event_map.get(event_id, {})

        title = ev.get("title", "Unknown Event")
        points = int(ev.get("points", 0))
        question = str(ev.get("question", "")).strip()

        if not question:
            question = "Question not set yet."

        self.progress_lbl.configure(text=f"Question {self.current_index + 1}/{total}")
        self.card_header.configure(text=f"{event_id} — {title} • {fmt_points(points)} pts")
        self.error_lbl.configure(text="", text_color=THEME["danger"])

        self.question_box.configure(state="normal")
        self.question_box.delete("1.0", "end")
        self.question_box.insert("1.0", question)
        self.question_box.configure(state="disabled")

        self.answer_entry.configure(state="normal")
        self.submit_btn.configure(state="normal")
        self.answer_entry.delete(0, "end")
        self.answer_entry.focus()

        self._is_submitting = False

    def submit_answer(self):
        if self._is_submitting:
            return

        s = self.app.session

        if self.current_index >= len(self.event_order):
            return

        event_id = self.event_order[self.current_index]
        ev = self.event_map.get(event_id, {})

        given = self.answer_entry.get().strip()
        if not given:
            self.error_lbl.configure(
                text="Please type an answer before submitting.",
                text_color=THEME["danger"],
            )
            return

        exp = expected_answers(ev)
        correct = is_answer_correct(given, exp)
        earned = int(ev.get("points", 0)) if correct else 0

        s["event_results"][event_id] = {
            "correct": correct,
            "given": given,
            "earned": earned,
        }

        self._is_submitting = True
        self.answer_entry.configure(state="disabled")
        self.submit_btn.configure(state="disabled")

        if correct:
            self.error_lbl.configure(
                text=f"Correct! +{fmt_points(earned)} points",
                text_color=THEME["success"],
            )
        else:
            self.error_lbl.configure(
                text="Wrong answer. 0 points",
                text_color=THEME["danger"],
            )

        self._transition_job = self.after(500, self._go_next)

    def _go_next(self):
        self._transition_job = None
        self.current_index += 1

        if self.current_index >= len(self.event_order):
            self.finish_answers()
            return

        self._show_current_event()

    def finish_answers(self):
        s = self.app.session
        selected = list(self.event_order)
        total = sum(int(s["event_results"].get(eid, {}).get("earned", 0)) for eid in selected)

        s["selected_event_ids"] = selected
        s["total_points"] = total

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if s["mode"] == "individual":
            record = {
                "type": "individual",
                "student_id": s["student_id"],
                "name": s["student_name"],
                "events": selected,
                "event_results": s["event_results"],
                "total_points": total,
                "created_at": now,
            }
        else:
            record = {
                "type": "team",
                "captain_id": s["student_id"],
                "team_name": s["team_name"],
                "members": s["team_members"],
                "events": selected,
                "event_results": s["event_results"],
                "total_points": total,
                "created_at": now,
            }

        add_participant(record)
        s["last_saved_record"] = record
        self.app.show("result")


# -------------------- RESULT SCREEN --------------------
class ResultScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=False)
        page.grid(row=0, column=0, sticky="nsew")
        page.main.grid_rowconfigure(0, weight=1)
        page.main.grid_columnconfigure(0, weight=1)

        self.result_card = ContentCard(page.main)
        self.result_card.configure(width=720, height=500)
        self.result_card.grid(row=0, column=0)
        self.result_card.grid_propagate(False)
        self.result_card.grid_columnconfigure(0, weight=1)

        self.title_lbl = ctk.CTkLabel(
            self.result_card,
            text="Competition Result",
            text_color=THEME["text"],
            font=font(30, "bold"),
            anchor="center",
            justify="center",
        )
        self.title_lbl.grid(row=0, column=0, sticky="ew", padx=28, pady=(42, 12))

        self.score_title_lbl = InfoLabel(
            self.result_card,
            text="Final Score",
            bold=True,
            size=12,
            color=THEME["muted"],
        )
        self.score_title_lbl.configure(anchor="center", justify="center")
        self.score_title_lbl.grid(row=1, column=0, sticky="ew", padx=28, pady=(0, 6))

        self.total_lbl = ctk.CTkLabel(
            self.result_card,
            text="",
            text_color=THEME["success"],
            font=font(50, "bold"),
            anchor="center",
            justify="center",
        )
        self.total_lbl.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 14))

        self.status_lbl = ctk.CTkLabel(
            self.result_card,
            text="",
            text_color=THEME["text"],
            font=font(24, "bold"),
            anchor="center",
            justify="center",
        )
        self.status_lbl.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 12))

        self.summary_lbl = ctk.CTkLabel(
            self.result_card,
            text="",
            text_color=THEME["text"],
            font=font(16),
            anchor="center",
            justify="center",
        )
        self.summary_lbl.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 34))

        self.back_btn = SecondaryButton(
            self.result_card,
            text="Back to Start",
            command=lambda: self.app.show("login"),
        )
        self.back_btn.grid(row=5, column=0, sticky="ew", padx=28, pady=(0, 28))

    def on_show(self):
        s = self.app.session
        record = s.get("last_saved_record")

        if not record:
            self.total_lbl.configure(text="")
            self.status_lbl.configure(text="No result found.")
            self.summary_lbl.configure(text="")
            return

        mode = record.get("type", "")
        total = int(record.get("total_points", 0))
        events = record.get("events", [])
        results = record.get("event_results", {})

        if mode == "individual":
            display_name = record.get("name", "Student")
        else:
            display_name = record.get("team_name", "Team")

        total_events = len(events)
        correct_count = sum(1 for r in results.values() if r.get("correct"))

        db = load_db()
        ev_map = {e["id"]: e for e in db.get("events", [])}
        max_possible = sum(int(ev_map.get(eid, {}).get("points", 0)) for eid in events)
        ratio = (total / max_possible) if max_possible > 0 else 0

        if total == 0:
            total_color = THEME["danger"]
            status_text = "No Points This Time 💔"
            status_color = THEME["danger"]
            summary_text = (
                f"{display_name}, better luck next time.\n\n"
                f"Correct Answers: {correct_count} / {total_events}"
            )
        elif ratio >= 0.7:
            total_color = THEME["success"]
            status_text = "Excellent Performance 🏆"
            status_color = THEME["success"]
            summary_text = (
                f"{display_name}, you did an amazing job!\n\n"
                f"Correct Answers: {correct_count} / {total_events}"
            )
        elif ratio >= 0.4:
            total_color = "#D97706"
            status_text = "Good Job 🎉"
            status_color = "#D97706"
            summary_text = (
                f"{display_name}, nice work!\n\n"
                f"Correct Answers: {correct_count} / {total_events}"
            )
        else:
            total_color = THEME["danger"]
            status_text = "Good Try 🙂"
            status_color = THEME["danger"]
            summary_text = (
                f"{display_name}, keep improving!\n\n"
                f"Correct Answers: {correct_count} / {total_events}"
            )

        self.total_lbl.configure(
            text=f"{fmt_points(total)} pts",
            text_color=total_color,
            font=font(50, "bold"),
        )
        self.status_lbl.configure(text=status_text, text_color=status_color)
        self.summary_lbl.configure(text=summary_text)


# -------------------- ADMIN DASHBOARD --------------------
class AdminDashboardScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app
        self.active_filter = "All"
        self.chart_canvas = None
        self.filter_buttons = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=True)
        page.grid(row=0, column=0, sticky="nsew")

        page.main.grid_columnconfigure(0, weight=1)
        page.main.grid_rowconfigure(0, weight=1)

        self.admin_scroll = ctk.CTkScrollableFrame(page.main, fg_color="transparent")
        self.admin_scroll.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.admin_scroll.grid_columnconfigure(0, weight=1)

        wrap = self.admin_scroll

        PageHeader(
            wrap,
            "Admin Dashboard",
            "Leaderboard sorted from highest to lowest total points.",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(THEME["header_top"], THEME["row_gap"]),
        )

        filter_card = ContentCard(wrap)
        filter_card.grid(row=1, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 10))
        filter_card.grid_columnconfigure((0, 1, 2), weight=1)

        self.filter_buttons["All"] = ctk.CTkButton(
            filter_card,
            text="All",
            height=40,
            corner_radius=12,
            command=lambda: self.set_filter("All"),
        )
        self.filter_buttons["All"].grid(row=0, column=0, sticky="ew", padx=(14, 8), pady=14)

        self.filter_buttons["Individuals"] = ctk.CTkButton(
            filter_card,
            text="Individuals",
            height=40,
            corner_radius=12,
            command=lambda: self.set_filter("Individuals"),
        )
        self.filter_buttons["Individuals"].grid(row=0, column=1, sticky="ew", padx=8, pady=14)

        self.filter_buttons["Teams"] = ctk.CTkButton(
            filter_card,
            text="Teams",
            height=40,
            corner_radius=12,
            command=lambda: self.set_filter("Teams"),
        )
        self.filter_buttons["Teams"].grid(row=0, column=2, sticky="ew", padx=(8, 14), pady=14)

        podium_card = ContentCard(wrap)
        podium_card.grid(row=2, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 10))
        podium_card.grid_columnconfigure((0, 1, 2), weight=1)

        InfoLabel(
            podium_card,
            text="Top 3 Winners",
            bold=True,
            size=12,
            color=THEME["muted"],
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=16, pady=(12, 8))

        self.podium = ctk.CTkFrame(podium_card, fg_color="transparent")
        self.podium.grid(row=1, column=0, columnspan=3, sticky="ew", padx=8, pady=(0, 12))
        self.podium.grid_columnconfigure((0, 1, 2), weight=1)

        chart_card = ContentCard(wrap)
        chart_card.grid(row=3, column=0, sticky="ew", padx=THEME["card_inner_pad"], pady=(0, 10))
        chart_card.grid_columnconfigure(0, weight=1)

        InfoLabel(
            chart_card,
            text="Top 10 Performance",
            bold=True,
            size=12,
            color=THEME["muted"],
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))

        self.chart_container = ctk.CTkFrame(chart_card, fg_color="transparent")
        self.chart_container.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 10))

        btn_row = create_action_row(
            wrap,
            row=4,
            columns=3,
            padx=THEME["card_inner_pad"],
            pady=(THEME["footer_top"], THEME["footer_bottom"]),
        )

        PrimaryButton(btn_row, text="Refresh", command=self.refresh).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10),
        )

        PrimaryButton(
            btn_row,
            text="Participants Details",
            command=lambda: self.app.show("participants_details"),
        ).grid(row=0, column=1, sticky="ew", padx=(10, 10))

        SecondaryButton(
            btn_row,
            text="Log out",
            command=lambda: self.app.show("login"),
        ).grid(row=0, column=2, sticky="ew", padx=(10, 0))

        self._refresh_filter_styles()

    def on_show(self):
        self.refresh()

    def set_filter(self, value: str):
        self.active_filter = value
        self._refresh_filter_styles()
        self.refresh()

    def _refresh_filter_styles(self):
        for key, btn in self.filter_buttons.items():
            if key == self.active_filter:
                btn.configure(
                    fg_color=THEME["primary"],
                    hover_color=THEME["primary_hover"],
                    text_color="white",
                    border_width=0,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color="#EEF2FF",
                    text_color=THEME["text"],
                    border_width=1,
                    border_color=THEME["border"],
                )

    def refresh(self):
        clear_children(self.podium, self.chart_container)
        self.chart_canvas = None

        db = load_db()
        participants = db.get("participants", [])

        if self.active_filter == "Individuals":
            participants = [p for p in participants if p.get("type") == "individual"]
        elif self.active_filter == "Teams":
            participants = [p for p in participants if p.get("type") == "team"]

        rows = []
        for p in participants:
            if p.get("type") == "individual":
                rows.append(
                    {
                        "display": p.get("name", ""),
                        "type": "Individual",
                        "points": int(p.get("total_points", 0)),
                    }
                )
            else:
                rows.append(
                    {
                        "display": p.get("team_name", ""),
                        "type": "Team",
                        "points": int(p.get("total_points", 0)),
                    }
                )

        rows.sort(key=lambda r: r["points"], reverse=True)

        medals = ["🥇", "🥈", "🥉"]
        medal_colors = ["#B45309", "#475569", "#92400E"]

        top3 = rows[:3]
        for i, r in enumerate(top3):
            card = ContentCard(self.podium)
            card.grid(row=0, column=i, sticky="ew", padx=8, pady=(0, 4))
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=medals[i],
                font=font(28, "bold"),
                text_color=medal_colors[i],
            ).grid(row=0, column=0, pady=(14, 6))

            ctk.CTkLabel(
                card,
                text=r["display"],
                text_color=THEME["text"],
                font=font(13, "bold"),
                wraplength=220,
                justify="center",
            ).grid(row=1, column=0, padx=12, pady=(0, 4))

            InfoLabel(
                card,
                text=f"{r['type']} • {fmt_points(r['points'])} pts",
                size=12,
            ).grid(row=2, column=0, pady=(0, 14))

        if not rows:
            InfoLabel(self.podium, text="No participants yet.").grid(row=0, column=0, sticky="w", padx=12, pady=8)

        top10 = rows[:10]
        if not top10:
            InfoLabel(self.chart_container, text="No data to display.").grid(
                row=0,
                column=0,
                sticky="w",
                padx=10,
                pady=8,
            )
        else:
            names = [r["display"] for r in top10]
            points = [int(r["points"]) for r in top10]

            fig = Figure(figsize=(8.4, 3.0), dpi=100)
            fig.patch.set_facecolor(THEME["surface"])
            ax = fig.add_subplot(111)
            ax.set_facecolor(THEME["surface"])

            colors = ["#22C55E", "#3B82F6", "#F59E0B", "#EF4444", "#8B5CF6", "#14B8A6"]

            for i in range(len(points) - 1):
                ax.plot(
                    [i, i + 1],
                    [points[i], points[i + 1]],
                    linewidth=3,
                    marker="o",
                    color=colors[i % len(colors)],
                )

            ax.set_title("Top 10 by Total Points", fontsize=11, pad=8)
            ax.set_xticks(range(len(names)))
            ax.set_xticklabels(names, rotation=25, ha="right", fontsize=8)
            ax.set_ylabel("Points", fontsize=9)
            ax.grid(axis="y", linewidth=0.8, alpha=0.25)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            fig.tight_layout()

            self.chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
            self.chart_canvas.draw()
            self.chart_canvas.get_tk_widget().grid(row=0, column=0, sticky="ew", padx=6, pady=4)




# -------------------- PARTICIPANTS DETAILS --------------------
class ParticipantsDetailsScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=THEME["page_max_width"], card=True)
        page.grid(row=0, column=0, sticky="nsew")

        wrap = page.main
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(2, weight=1)

        PageHeader(
            wrap,
            "Participants Details",
            "All participants and the events they joined.",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(THEME["header_top"], THEME["row_gap"]),
        )

        table_card = ContentCard(wrap)
        table_card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=THEME["card_inner_pad"],
            pady=(0, THEME["row_gap"]),
        )
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        InfoLabel(
            table_card,
            text="Participants",
            bold=True,
            size=12,
            color=THEME["muted"],
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 6))

        self.table = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self.table.grid_columnconfigure(0, weight=1)

        btn_row = create_action_row(
            wrap,
            row=2,
            columns=1,
            padx=THEME["card_inner_pad"],
            pady=(THEME["footer_top"], THEME["footer_bottom"]),
        )

        SecondaryButton(
            btn_row,
            text="Back to Dashboard",
            command=lambda: self.app.show("admin"),
        ).grid(row=0, column=0, sticky="ew")

    def on_show(self):
        clear_children()

        db = load_db()
        participants = db.get("participants", [])

        if not participants:
            InfoLabel(self.table, text="No participants yet.").grid(sticky="w", padx=16, pady=16)
            return

        header = TableRowCard(self.table)
        header.grid_configure(pady=(8, 6))

        grid_table_cell(header, "Name", 0, bold=True)
        grid_table_cell(header, "Type", 1, bold=True)
        grid_table_cell(header, "Events", 2, bold=True)
        grid_table_cell(header, "Points", 3, bold=True, align="e")

        for p in participants:
            if p.get("type") == "individual":
                name = p.get("name", "")
                p_type = "Individual"
            else:
                name = p.get("team_name", "")
                p_type = "Team"

            events = ", ".join(p.get("events", []))
            points = fmt_points(int(p.get("total_points", 0)))

            row = TableRowCard(self.table)
            grid_table_cell(row, name, 0)
            grid_table_cell(row, p_type, 1, muted=True)
            grid_table_cell(row, events, 2)
            grid_table_cell(row, points, 3, bold=True, align="e")

class ContactUsScreen(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color=THEME["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        page = PageShell(self, max_width=320, card=True)
        page.grid(row=0, column=0, sticky="nsew")

        wrap = page.main
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(1, weight=1)

        PageHeader(
            wrap,
            "Contact Us",
            "Fill in the form below and send your message.",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=THEME["card_inner_pad"],
            pady=(THEME["header_top"], THEME["header_bottom"]),
        )

        form_card = ContentCard(wrap)
        form_card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=THEME["card_inner_pad"],
            pady=(0, 8),
        )
        form_card.grid_columnconfigure(0, weight=1)

        inner = ctk.CTkFrame(form_card, fg_color="transparent")
        inner.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        inner.grid_columnconfigure(0, weight=1)

        InfoLabel(inner, text="Full Name", bold=True, size=12).grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        self.name_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your full name",
            height=THEME["input_height"],
            corner_radius=THEME["radius_md"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.name_entry.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        add_focus_ring(self.name_entry)

        InfoLabel(inner, text="Email", bold=True, size=12).grid(
            row=2, column=0, sticky="w", pady=(0, 6)
        )
        self.email_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your email",
            height=THEME["input_height"],
            corner_radius=THEME["radius_md"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.email_entry.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        add_focus_ring(self.email_entry)

        InfoLabel(inner, text="Subject", bold=True, size=12).grid(
            row=4, column=0, sticky="w", pady=(0, 6)
        )
        self.subject_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter subject",
            height=THEME["input_height"],
            corner_radius=THEME["radius_md"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border"],
        )
        self.subject_entry.grid(row=5, column=0, sticky="ew", pady=(0, 12))
        add_focus_ring(self.subject_entry)

        InfoLabel(inner, text="Message", bold=True, size=12).grid(
            row=6, column=0, sticky="w", pady=(0, 6)
        )
        self.message_box = ctk.CTkTextbox(
            inner,
            height=50,
            corner_radius=THEME["radius_md"],
            fg_color=THEME["field_bg"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["text"],
            font=font(14),
        )
        self.message_box.grid(row=7, column=0, sticky="ew", pady=(0, 12))

        self.error_lbl = InfoLabel(
            inner,
            text="",
            color=THEME["danger"],
            bold=True,
            size=12,
        )
        self.error_lbl.grid(row=8, column=0, sticky="w", pady=(0, 8))

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.grid(row=9, column=0, sticky="ew", pady=(6, 0))
        btn_row.grid_columnconfigure((0, 1), weight=1)

        SecondaryButton(
            btn_row,
            text="Back",
            command=lambda: self.app.show("login"),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        PrimaryButton(
            btn_row,
            text="Send Message",
            command=self.send_message,
        ).grid(row=0, column=1, sticky="ew", padx=(10, 0))

    def on_show(self):
        self.clear_form()
        self.error_lbl.configure(text="")

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.subject_entry.delete(0, "end")
        self.message_box.delete("1.0", "end")

    def send_message(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        subject = self.subject_entry.get().strip()
        message = self.message_box.get("1.0", "end").strip()

        if not name or not email or not subject or not message:
            self.error_lbl.configure(text="Please fill in all fields.")
            return

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.edu$"

        if not re.match(pattern, email):
            self.error_lbl.configure(
                text="Please enter a valid university email (.edu)."
            )
            return

        record = {
            "name": name,
            "email": email,
            "subject": subject,
            "message": message,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        add_contact_message(record)

        self.error_lbl.configure(text="")
        messagebox.showinfo(
            "Message Sent",
            "Your message has been sent successfully."
        )
        self.clear_form()

# -------------------- ENTRY POINT --------------------
if __name__ == "__main__":
    ensure_db()
    ensure_events_schema()
    App().mainloop()