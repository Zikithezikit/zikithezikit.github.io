"""Figures for the learned compression post. Run: python3 _figures/2026-02-17-ai-data-compression/make_figures.py"""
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


def rd_chart():
    """R(D) of a Gaussian source with variance 4 (section 03)."""
    import matplotlib.pyplot as plt
    import numpy as np

    bs.apply()
    sigma2 = 4
    fig, ax = plt.subplots(figsize=(8, 5))
    d = np.linspace(0.2, 5, 400)
    ax.plot(d, np.maximum(0, 0.5 * np.log2(sigma2 / d)), color=C["blue"], lw=2.2)
    for D in (4, 2, 1, 0.5, 0.25):
        R = 0.5 * math.log2(sigma2 / D)
        ax.plot([D], [R], "o", color=C["blue"], ms=6)
        ax.annotate(f"D = {D:g}, R = {R:.2f}", (D, R), textcoords="offset points", xytext=(9, 4),
                    fontsize=10.5, color=C["ink"])
    ax.set_xlim(0, 5.2)
    ax.set_ylim(-0.1, 2.3)
    ax.set_xlabel("distortion D (mean squared error)")
    ax.set_ylabel("rate R(D), bits per sample")
    bs.titles(fig, "Each extra bit divides the distortion by 4",
              "Rate-distortion function of a Gaussian source with variance 4, from the formula.")
    bs.save_png(fig, OUT / "rate-distortion.png",
                alt="Curve of the rate R against the distortion D for a Gaussian source with variance 4: 2 bits at D = 0.25, 1.5 at 0.5, 1 at 1, 0.5 at 2 and 0 at D = 4 and above",
                caption="The table as a curve. Below the curve no code exists. Above D = 4 the rate is zero.")


def savings_chart():
    """Figure 11 of Minnen et al. (section 06)."""
    import matplotlib.pyplot as plt

    bs.apply()
    rows = [("WebP", 32.06, "gray"), ("JPEG 2000 (OpenJPEG)", 38.02, "gray"), ("scale hyperprior", 52.52, "blue"),
            ("BPG (4:4:4)", 56.19, "gray"), ("hyperprior with\nautoregressive context", 59.84, "blue")]
    fig, ax = plt.subplots(figsize=(8, 4.9))
    bars = ax.barh([r[0] for r in rows], [r[1] for r in rows], color=[C[r[2]] for r in rows])
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlim(0, 70)
    for b, r in zip(bars, rows):
        ax.text(r[1] + 0.8, b.get_y() + b.get_height() / 2, f"{r[1]:.2f}%", va="center", fontsize=10.5, color=C["ink"])
    ax.set_xlabel("bits saved against JPEG (4:2:0) at equal PSNR")
    bs.titles(fig, "Learned codecs against hand-built ones", "Average over the 24 Kodak images. Blue bars are learned codecs. Source: Minnen et al., Figure 11.")
    bs.save_png(fig, OUT / "savings.png",
                alt="Bars of bits saved against JPEG at equal PSNR: WebP 32.06%, JPEG 2000 38.02%, the scale hyperprior 52.52%, BPG 56.19% and the hyperprior with autoregressive context 59.84%",
                caption="The table as bars. Blue bars are learned codecs.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    rd_chart()
    savings_chart()
