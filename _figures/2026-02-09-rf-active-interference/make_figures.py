"""Figures for the spread spectrum post. Run: python3 _figures/2026-02-09-rf-active-interference/make_figures.py"""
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


CODE = [1, 1, -1, 1, -1, 1, 1, -1]   # the made-up 8-chip code of section 03
A = 3                                 # the made-up constant interferer


def despread_chart():
    """The -1 row of the table in section 03, chip by chip."""
    import matplotlib.pyplot as plt

    bs.apply()
    b = -1
    received = [b * c + A for c in CODE]
    product = [r * c for r, c in zip(received, CODE)]
    y = sum(product) / len(CODE)
    assert received == [2, 2, 4, 2, 4, 2, 2, 4] and y == -0.25
    chips = list(range(1, 9))
    fig, axes = plt.subplots(3, 1, figsize=(8, 5.6), sharex=True)
    rows = [(CODE, "code", C["gray"]), (received, "received\n= bit × code + 3", C["red"]),
            (product, "received × code", C["blue"])]
    for ax, (vals, label, col) in zip(axes, rows):
        bars = ax.bar(chips, vals, color=col, width=0.62)
        ax.axhline(0, color=C["line"], lw=1)
        ax.set_ylim(-6.6, 6.6)
        ax.set_yticks([-4, 0, 4])
        ax.set_ylabel(label, rotation=0, ha="right", va="center", labelpad=8)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + (0.45 if v > 0 else -0.45), f"{v:+d}".replace("-", "−"),
                    ha="center", va="bottom" if v > 0 else "top", fontsize=10, color=C["ink"])
    axes[2].set_xticks(chips)
    axes[2].set_xlabel("chip")
    axes[2].text(8.45, 5.0, "sum −2, mean −0.25: read as −1", ha="right", va="center", fontsize=10.5, color=C["blue_dark"])
    bs.titles(fig, "Despreading a bit of −1 under an interferer of +3",
              "The made-up 8-chip code of section 03. Multiplying by the code again leaves the bit and cancels most of the +3.")
    fig.subplots_adjust(left=0.2)
    bs.save_png(fig, OUT / "despread.png",
                alt="Three rows of 8 bars for a data bit of −1: the code, the received chips 2, 2, 4, 2, 4, 2, 2, 4, and their products with the code, which add up to −2 and average −0.25",
                caption="The −1 row of the table, chip by chip. The code and the interferer are made up for the example.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    despread_chart()
