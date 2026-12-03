"""Figures for the radar gun post. Run: python3 _figures/2026-02-11-radar-guns-wave-compression/make_figures.py"""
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

import math


def angle_chart():
    """The table of section 05 as a curve: reading = 100 cos(angle)."""
    import matplotlib.pyplot as plt
    import numpy as np

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 5))
    a = np.linspace(0, 62, 200)
    ax.plot(a, 100 * np.cos(np.radians(a)), color=C["blue"], lw=2.2)
    ax.axhline(100, color=C["gray"], lw=1.2, ls="--")
    ax.text(61.5, 101.5, "true speed, 100 km/h", ha="right", fontsize=10.5, color=C["muted"])
    for ang in (0, 5, 10, 20, 30, 45, 60):
        r = 100 * math.cos(math.radians(ang))
        ax.plot([ang], [r], "o", color=C["blue"], ms=6)
        ax.annotate(f"{r:.1f}", (ang, r), textcoords="offset points", xytext=(7, 5) if ang >= 20 else (5, -17),
                    fontsize=10.5, color=C["ink"])
    ax.set_xlim(-2, 63)
    ax.set_ylim(40, 108)
    ax.set_xticks([0, 5, 10, 20, 30, 45, 60])
    ax.set_xticklabels([f"{t}°" for t in (0, 5, 10, 20, 30, 45, 60)])
    ax.set_xlabel("angle between the car's path and the line to the gun")
    ax.set_ylabel("reading (km/h)")
    bs.titles(fig, "The reading falls with the angle", "A car at 100 km/h. Reading = 100 × cos θ, computed from the formula.")
    bs.save_png(fig, OUT / "angle.png",
                alt="Curve of the gun's reading against the angle for a car at 100 km/h: 100.0 at 0 degrees, 99.6 at 5, 98.5 at 10, 94.0 at 20, 86.6 at 30, 70.7 at 45 and 50.0 at 60",
                caption="The table as a curve. Formula values, not measurements of a real gun.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    angle_chart()
