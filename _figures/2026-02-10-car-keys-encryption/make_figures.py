"""Figures for the car keys post. Run: python3 _figures/2026-02-10-car-keys-encryption/make_figures.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402
from sketch import Sketch  # noqa: E402

SLUG = HERE.name
OUT = ROOT / "assets" / "images" / SLUG
C = bs.COLORS


W = 4   # acceptance window of the toy


def counters(s, x0, y, n, last, size, gap, font):
    """A row of counters: behind the car, inside the window of W, further ahead."""
    for c in range(1, n + 1):
        role = "neutral" if c <= last else "main" if c <= last + W else "amber"
        s.box(x0 + (c - 1) * (size + gap), y, size, size, str(c), role, size=font)


def window_diagram():
    """Which counters the toy car accepts, before and after press 4 (sections 04 and 05)."""
    s = Sketch()
    size, gap, x0 = 40, 8, 110
    X = lambda c: x0 + (c - 1) * (size + gap)
    s.text(0, 0, 900, 34, "Which counters the car accepts", size=22, bold=True)
    s.text(0, 34, 900, 26, "the toy of sections 04 and 05: window W = 4, resynchronization window R = 64", size=14, color="muted")
    for y, last, title, marks in ((86, 1, "car at 1", {4: "press 4: accept"}),
                                  (206, 4, "car at 4", {2: "replay of 2: reject", 14: "press 14: held, then press 15: accept"})):
        s.text(0, y, x0 - 12, size, title, size=15, color="muted", align="right")
        counters(s, x0, y, 16, last, size, gap, 15)
        for c, label in marks.items():
            w = 320 if c == 14 else 180
            s.text(X(c) + size / 2 - (w - 60 if c == 14 else w / 2), y + size + 6, w, 28, label, size=14,
                   align="right" if c == 14 else "center")
    for k, (role, label, w) in enumerate((("neutral", "behind the car: rejected", 200),
                                          ("main", "next 4 counters: accepted", 210),
                                          ("amber", "further ahead: held until the next counter follows", 400))):
        x = 60 + (0, 240, 490)[k]
        s.box(x, 316, 22, 22, "", role)
        s.text(x + 30, 312, w, 30, label, size=14, color="muted", align="left")
    s.save(HERE / "window.drawio", OUT / "window.png",
           alt="Two rows of counters 1 to 16. With the car at counter 1, counters 2 to 5 are accepted, so press 4 opens the car. With the car at counter 4, counters 1 to 4 are rejected, 5 to 8 are accepted, and press 14 is held until press 15 follows",
           caption="The windows of the toy. Each accepted code moves the window forward, and it never moves back.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    window_diagram()
