"""Figures for the {{SLUG}} post. Run: python3 _figures/{{SLUG}}/make_figures.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402
from sketch import Sketch  # noqa: E402

OUT = ROOT / "assets" / "images" / "{{SLUG}}"


def example_chart():
    import matplotlib.pyplot as plt

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    labels, values = ["A", "B", "C"], [3.2, 5.1, 4.4]
    bars = ax.bar(labels, values, color=bs.COLORS["blue"])
    ax.bar_label(bars, fmt="%.1f")
    bs.titles(fig, "What the chart answers", "Units, and where the numbers come from")
    bs.save_png(fig, OUT / "example.png", alt="Bars for A, B and C: B is highest at 5.1",
                caption="Made-up numbers. Replace with the real source.")


def example_diagram():
    s = Sketch()
    s.text(0, 0, 840, 34, "What the diagram shows", size=22, bold=True)
    a = s.box(0, 70, 200, 70, "<b>input</b>", "neutral")
    b = s.box(320, 70, 200, 70, "<b>step</b><br><small>short detail</small>", "main")
    c = s.box(640, 70, 200, 70, "<b>output</b>", "data")
    s.arrow(a, b)   # straight arrows only between boxes in one row or one column
    s.arrow(b, c)
    s.save(HERE / "example.drawio", OUT / "example.png", alt="Input goes to a step, which produces the output")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    # example_chart()
    # example_diagram()
