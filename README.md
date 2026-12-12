About ROCKET

ROCKET is a terminal panel built 100% in pure Python, with zero external dependencies — just the language's standard library. The project was born from the idea of creating something visually polished and professional running directly in the terminal, using only ANSI escape codes to draw true 24-bit colors, smooth animations, and a clean interface organized into boxes and frames, without needing any graphics library, framework, or complicated setup.

It features a key-protected login screen, a bulk unique-key generation system (in the AAAA-AAAA-AAAA format), and a signature visual effect — a red/cyan wave that continuously sweeps across the credit text, running on its own background thread without ever freezing or interfering with what the user is typing.

Advantages
Zero dependencies: runs on any machine with Python 3.7+ installed — no pip install required. Download it, run it.
Fully cross-platform: works on Linux, macOS, and Windows (with automatic ANSI support on Windows via SetConsoleMode).
Professional-looking visuals: smooth color gradients, mathematically driven animations (sine-wave functions) instead of static colors, and Unicode-bordered boxes that are perfectly aligned and closed on every side.
Lightweight performance: everything runs with very low CPU usage, since animations use small controlled delays (time.sleep) instead of tight, aggressive loops.
Guaranteed-unique key generation: the system keeps an in-memory cache of everything already generated, preventing any duplicates even across thousands of keys in a row — tested and validated with over 5,000 generations with zero repeats.
Thread-safe: every write to the terminal is synchronized through a lock, so the credit animation never corrupts or garbles the rest of the screen, even while running in parallel with the rest of the program.
Open-source and educational: works as a practical example of how to manipulate the terminal with pure ANSI — RGB colors, cursor positioning, threads, and animated text interfaces — without relying on libraries like curses, rich, or blessed.
Easy to customize: all the ASCII art, color palette, text, and animation speeds are centralized as variables at the top of the file, making it simple to fork and personalize.
Permissive license (MIT): anyone can use, copy, modify, and distribute the project freely, including in commercial projects.

Whether you want to study how terminal animations work, need a nice login-panel base for other Python projects, or just like the retro-hacker aesthetic of a colorful terminal, ROCKET delivers that in a simple, lightweight, fully open-source package.
