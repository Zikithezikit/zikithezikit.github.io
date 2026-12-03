"""Figures for the Kyber post. Run: python3 _figures/2026-02-07-kyber-crystal-cryptography/make_figures.py"""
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


def decode_line():
    """Where w lands modulo 97, and which bit it reads as (section 05)."""
    s = Sketch()
    x0, px = 40, 8.5                       # 8.5 px per value, 0..96
    X = lambda v: x0 + v * px
    s.text(x0, 0, 97 * px, 34, "Reading the bit from w", size=22, bold=True)
    s.text(x0, 34, 97 * px, 26, "values modulo 97. The bit 1 is sent as 48, the bit 0 as 0", size=14, color="muted")
    for a, b, label, role in ((0, 24, "<b>reads 0</b><br><small>0 to 24</small>", "data"),
                              (25, 72, "<b>reads 1</b><br><small>25 to 72</small>", "main"),
                              (73, 96, "<b>reads 0</b><br><small>73 to 96</small>", "data")):
        s.box(X(a), 90, (b - a + 1) * px - 4, 70, label, role, size=16)
    for v, col, label in ((4, "green", "w = 4<br><small>bit 0 plus noise of 4</small>"),
                          (52, "blue", "w = 52<br><small>bit 1 plus noise of 4</small>")):
        s.line(X(v), 222, X(v), 166, color=col, head="block")
        s.text(X(v) - 20, 224, 220, 46, label, size=15, align="left")
    s.save(HERE / "decode-line.drawio", OUT / "decode-line.png",
           alt="A number line from 0 to 96. Values from 25 to 72 read as the bit 1 and the rest read as the bit 0. Alice's value 52 is 4 away from 48 and reads as 1. With the bit 0 the value is 4 and reads as 0",
           caption="The toy's decoding rule. The noise moved each value 4 steps from its encoding. It has to pass 24 to flip the bit.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    decode_line()
