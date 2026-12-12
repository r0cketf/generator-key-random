ROCKET

A colorful, dependency-free terminal login panel with bulk unique-key generation — pure Python, no external packages.

┌─ R0CKET v1.0 ──────────────────────────────┐
│         /\           ROCKET                 │
│        /  \          ----------             │
│       /    \         main panel             │
│      |      |                               │
│      |  []  |                               │
│      |      |                               │
│     /|      |\                              │
│    / |      | \                             │
│      |      |                               │
│     /        \                              │
│    / /\    /\ \                             │
│   /_/  \  /  \_\                            │
│ credits  owner: r0cket                      │
└──────────────────────────────────────────────┘
Features
Animated rocket splash screen on boot
Key-protected login screen (fixed master key + generated keys)
Bulk unique key generation, streamed live to the terminal
A continuously animated red/cyan "owner" credit wave that runs the whole time the app is open, without ever interfering with your typing
Zero dependencies — just the Python standard library
Requirements
Python 3.7+
A terminal that supports 24-bit (truecolor) ANSI escape codes and UTF-8 (most modern terminals — iTerm2, Windows Terminal, GNOME Terminal, Alacritty, etc.)
Usage
bash
python3 rocket.py

Log in with the master key:

ROCKET

or with any key generated from the Generate unique keys in bulk menu option (they're saved to keys.txt and accepted at login too).

Menu
Option	Description
[1]	Generate unique keys non-stop (AAAA-AAAA-AAAA format) until Ctrl+C
[2]	List every key generated so far
[3]	About
[0]	Exit
How the key generation stays unique

Every generated key is checked against an in-memory set seeded from keys.txt before being accepted, so collisions are regenerated on the spot — the stream you see is always duplicate-free, even across tens of thousands of keys.

License

MIT — see LICENSE.