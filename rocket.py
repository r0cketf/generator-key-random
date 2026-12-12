#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROCKET — a colorful terminal login panel with bulk key generation.
No external dependencies. Python 3.7+.

    python3 rocket.py

Master key: ROCKET   (always works)
Generated keys are saved to keys.txt and also accepted at login.
"""

import os
import re
import sys
import time
import math
import random
import string
import threading

VERSION = "1.0"

# ---------------------------------------------------------------- ansi ----
R     = "\033[0m"
HOME  = "\033[H"
CLR   = "\033[2J"
SAVE  = "\033[s"
REST  = "\033[u"
EOL   = "\033[K"
HIDE  = "\033[?25l"
SHOW  = "\033[?25h"
DIM   = "\033[2m"
BOLD  = "\033[1m"

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def vislen(s):
    """Visible length of a string, ignoring ANSI escape codes."""
    return len(_ANSI_RE.sub("", s))


def fg(c):
    return "\033[38;2;%d;%d;%dm" % c


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def vt():
    """Enable ANSI / truecolor escape sequences on Windows terminals."""
    if os.name == "nt":
        try:
            import ctypes
            k = ctypes.windll.kernel32
            k.SetConsoleMode(k.GetStdHandle(-11), 7)
        except Exception:
            pass


# --------------------------------------------------------------- theme ----
WHITE  = (235, 235, 240)
GRAY   = (110, 110, 110)
FLAME  = ((255, 200, 40), (255, 60, 40))
CYANB  = ((0, 220, 255), (255, 60, 70))     # cyan -> red, used for the title
REDH   = (255, 70, 70)
CYANH  = (60, 220, 235)
NEON   = (190, 90, 255)
GREEN  = (90, 255, 130)
REDC   = (255, 80, 80)
YELLOW = (255, 210, 60)

CREDIT = "owner: r0cket"

KEYS_FILE  = "keys.txt"
MASTER_KEY = "ROCKET"
TITLE      = "ROCKET"

ROCKET = [
    "        /\\        ",
    "       /  \\       ",
    "      /    \\      ",
    "     |      |     ",
    "     |  []  |     ",
    "     |      |     ",
    "    /|      |\\    ",
    "   / |      | \\   ",
    "     |      |     ",
    "    /        \\    ",
    "   / /\\    /\\ \\   ",
    "  /_/  \\  /  \\_\\  ",
]
ART_ROWS = len(ROCKET)

STDOUT_LOCK = threading.Lock()


def safe_write(s):
    with STDOUT_LOCK:
        sys.stdout.write(s)
        sys.stdout.flush()


def safe_print(s=""):
    safe_write(s + "\n")


def clear_term():
    safe_write(CLR + HOME)


def credit_wave(t, speed=5.0, width=0.55):
    """'owner: r0cket' with a red/cyan wave sweeping left to right."""
    out = []
    for i, ch in enumerate(CREDIT):
        if ch == " ":
            out.append(" ")
            continue
        v = (0.5 + 0.5 * math.sin(i * width - t * speed)) ** 1.4
        out.append(fg(lerp(REDH, CYANH, v)) + ch)
    return "".join(out) + R


# ---------------------------------------------------------- credit wave ----
class CreditAnimator:
    """Keeps the 'owner: r0cket' wave running forever, on one fixed row
    inside the banner's frame, without disturbing the input() cursor.
    Pausable, so it never chases the cursor through scrolling output."""

    def __init__(self, fps=20):
        self.fps = fps
        self.t0 = time.time()
        self.row = ART_ROWS + 2      # updated by banner() on every redraw
        self.pad = 0                 # inner width available for the wave text
        self._stop = threading.Event()
        self._active = threading.Event()
        self._active.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()

    def set_geometry(self, row, inner_width):
        self.row = row
        self.pad = inner_width

    def pause(self):
        # grabs the same lock the writer uses, so this can't return until
        # any write already in flight has fully finished — the caller is
        # then guaranteed no stray frame lands after this.
        with STDOUT_LOCK:
            self._active.clear()

    def resume(self):
        with STDOUT_LOCK:
            self._active.set()

    def _loop(self):
        while not self._stop.is_set():
            with STDOUT_LOCK:
                # the active check happens INSIDE the lock, so it can never
                # race against pause()/resume() grabbing the same lock
                if self._active.is_set():
                    t = time.time() - self.t0
                    label = DIM + "credits  " + R + credit_wave(t)
                    pad = max(0, self.pad - vislen(label))
                    line = "│ " + label + " " * pad + " │"
                    sys.stdout.write(SAVE + f"\033[{self.row};1H   " + line + EOL + REST)
                    sys.stdout.flush()
            time.sleep(1.0 / self.fps)


CREDITS = CreditAnimator()


# ----------------------------------------------------------- splash ----
def intro(seconds=1.6):
    safe_write(HIDE)
    t0 = time.time()
    rw = max(len(l) for l in ROCKET)
    while time.time() - t0 < seconds:
        t = time.time() - t0
        clear_term()
        out = []
        for i, line in enumerate(ROCKET):
            flame_bonus = ""
            if i >= len(ROCKET) - 3:
                flame_bonus = fg(lerp(FLAME[0], FLAME[1], (math.sin(t * 10 + i) + 1) / 2))
            out.append("   " + (flame_bonus or fg(WHITE)) + line.ljust(rw) + R)
        out.append("")
        title_line = "   "
        for c, ch in enumerate(TITLE):
            if ch == " ":
                title_line += ch
                continue
            v = (0.5 + 0.5 * math.sin(c * 0.6 - t * 3)) ** 1.5
            title_line += fg(lerp(CYANB[0], CYANB[1], v)) + ch
        out.append(title_line + R)
        dots = "." * (int(t * 3) % 4)
        out.append("   " + DIM + fg(GRAY) + "booting" + dots + R)
        safe_write("\n".join(out) + "\n")
        time.sleep(0.05)
    safe_write(SHOW)


# ----------------------------------------------------------- banner ----
def _title_colored():
    out = ""
    for c, ch in enumerate(TITLE):
        if ch == " ":
            out += ch
            continue
        v = (0.5 + 0.5 * math.sin(c * 0.6)) ** 1.5
        out += fg(lerp(CYANB[0], CYANB[1], v)) + ch
    return out + R


def banner(subtitle=""):
    """Draws the rocket + title + subtitle inside one clean closed frame,
    with a reserved row for the credit wave kept perfectly aligned."""
    clear_term()
    rw = max(len(l) for l in ROCKET)
    gap = "   "

    sep = "-" * (len(TITLE) + 4)
    side_plain = [TITLE, sep, subtitle or ""]
    side_colored = [_title_colored(), DIM + fg(GRAY) + sep + R, DIM + fg(GRAY) + (subtitle or "") + R]
    while len(side_plain) < ART_ROWS:
        side_plain.append("")
        side_colored.append("")

    plain_rows = [ROCKET[i].ljust(rw) + gap + side_plain[i] for i in range(ART_ROWS)]
    credit_plain = "credits  " + CREDIT
    inner_w = max(max(len(l) for l in plain_rows), len(credit_plain), len(TITLE) + len(f" v{VERSION} "))

    top = "┌─ " + fg(NEON) + "R0CKET" + R + f" v{VERSION} " + "─" * max(0, inner_w - len(TITLE) - len(f" v{VERSION} ") + 1) + "┐"
    bot = "└" + "─" * (inner_w + 2) + "┘"

    lines = [top]
    for i in range(ART_ROWS):
        colored = fg(WHITE) + ROCKET[i].ljust(rw) + R + gap + side_colored[i]
        pad = inner_w - len(plain_rows[i])
        lines.append("│ " + colored + " " * max(0, pad) + " │")

    credit_row = len(lines) + 1   # +1 because lines[0] is the top border -> this is the terminal row after it prints
    lines.append(" " * (inner_w + 4))   # placeholder, the animator thread repaints this row
    lines.append(bot)

    safe_write("\n".join("   " + l for l in lines) + "\n\n")
    CREDITS.set_geometry(credit_row, inner_w)
    return inner_w


# -------------------------------------------------------------- box ----
def box(title, items, color=NEON, min_width=0):
    """items: list of (tag, text). A box with both sides properly closed."""
    tag_w = max(len(t) for t, _ in items)
    txt_w = max(len(x) for _, x in items)
    inner = max(tag_w + txt_w + 1, len(title) + 2, min_width)

    top = "┌─ " + title + " " + "─" * max(0, inner - len(title) - 1) + "─┐"
    bot = "└" + "─" * (len(top) - 2) + "┘"

    safe_print("   " + fg(color) + top + R)
    for tag, text in items:
        row = f" {tag.ljust(tag_w)} {text.ljust(txt_w)} "
        pad = (len(top) - 2) - len(row)
        if pad > 0:
            row += " " * pad
        safe_print("   " + fg(color) + "│" + R + fg(YELLOW) + row[:tag_w + 1] + R
                    + fg(WHITE) + row[tag_w + 1:] + R + fg(color) + "│" + R)
    safe_print("   " + fg(color) + bot + R)
    return len(top) - 2


# ------------------------------------------------------------- keys ----
def load_keys():
    if not os.path.isfile(KEYS_FILE):
        open(KEYS_FILE, "w").write("")
        return []
    return [l.strip() for l in open(KEYS_FILE, encoding="utf-8") if l.strip()]


def save_key(key):
    with open(KEYS_FILE, "a", encoding="utf-8") as f:
        f.write(key + "\n")


def _random_key():
    alphabet = string.ascii_uppercase + string.digits
    parts = ["".join(random.choice(alphabet) for _ in range(4)) for _ in range(3)]
    return "-".join(parts)


def generate_unique_key(existing):
    """Generates a key guaranteed not to collide with anything in `existing`
    (a set kept in memory) nor with what is already on disk, saves it, and
    adds it to `existing` so the very next call stays unique too."""
    key = _random_key()
    while key in existing:
        key = _random_key()
    existing.add(key)
    save_key(key)
    return key


def check_key(k):
    if k == MASTER_KEY:
        return True
    return k in load_keys()


def mass_generate():
    """Generates and prints unique keys non-stop, one per line, until Ctrl+C."""
    CREDITS.pause()   # the output scrolls, so the fixed credit row has to stand down
    try:
        safe_print("   " + DIM + "generating unique keys non-stop - ctrl+c to stop" + R)
        safe_print()
        existing = set(load_keys())
        n = 0
        try:
            while True:
                k = generate_unique_key(existing)
                n += 1
                tag = f"   {fg(GRAY)}[{n:>5}]{R} "
                safe_print(tag + fg(GREEN) + k + R)
                time.sleep(0.06)
        except KeyboardInterrupt:
            safe_print("")
            safe_print("   " + fg(YELLOW) + f"stopped - {n} unique keys generated and saved to {KEYS_FILE}" + R)
    finally:
        CREDITS.resume()


def list_keys():
    CREDITS.pause()
    try:
        keys = load_keys()
        if not keys:
            safe_print("   " + DIM + "no keys generated yet." + R)
        else:
            for i, k in enumerate(keys, 1):
                safe_print(f"   {i:>4}. " + fg(NEON) + k + R)
    finally:
        CREDITS.resume()


def login():
    banner("restricted access - enter your key")
    tries = 0
    while tries < 5:
        k = input("   " + fg(WHITE) + "key > " + R).strip()
        if check_key(k):
            safe_print("   " + fg(GREEN) + "+ access granted" + R)
            time.sleep(0.5)
            return True
        safe_print("   " + fg(REDC) + "x invalid key" + R)
        tries += 1
    safe_print("   " + fg(REDC) + "attempt limit reached." + R)
    return False


# -------------------------------------------------------------- menu ----
MENU = [
    ("[1]", "Generate unique keys in bulk"),
    ("[2]", "List generated keys"),
    ("[3]", "About"),
    ("[0]", "Exit"),
]


def main_menu():
    while True:
        frame_w = banner("main panel")
        box("menu", MENU, min_width=frame_w)
        opt = input("\n   " + fg(NEON) + "> " + R).strip()

        if opt == "1":
            mass_generate()
            input("\n   enter to continue...")

        elif opt == "2":
            list_keys()
            input("\n   enter to continue...")

        elif opt == "3":
            safe_print("   " + fg(NEON) + TITLE + R + f" v{VERSION} - terminal login panel.")
            safe_print("   " + DIM + "fixed master key + unique bulk-generated keys." + R)
            safe_print("   " + DIM + "https://github.com/" + R + fg(CYANH) + "r0cketf" + R)
            input("\n   enter to continue...")

        elif opt == "0":
            safe_print("\n   " + fg(NEON) + "bye" + R + "\n")
            return

        else:
            time.sleep(0.2)


def main():
    vt()
    intro()
    CREDITS.start()
    try:
        if login():
            main_menu()
        else:
            sys.exit(1)
    finally:
        CREDITS.stop()
        safe_write(SHOW)


if __name__ == "__main__":
    main()
