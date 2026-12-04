"""Figures for the domain-specific models post. Run: python3 _figures/2026-02-09-domain-specific-language-models/make_figures.py"""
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


def tokens_chart():
    """Token counts quoted in sections 03, 04 and 08."""
    import matplotlib.pyplot as plt

    bs.apply()
    rows = [  # label, tokens in billions, colour
        ("Llama 2, pretraining", 2000, "gray"),
        ("Code Llama 70B, added on top", 1000, "green"),
        ("BloombergGPT, tokens available", 709, "light_blue"),
        ("BloombergGPT, tokens trained on", 569, "blue"),
        ("Code Llama 7B to 34B, added on top", 500, "green"),
        ("5,000 runbook pages (made up)", 0.01, "gold"),
    ]
    fig, ax = plt.subplots(figsize=(8, 4.9))
    labels = [r[0] for r in rows][::-1]
    values = [r[1] for r in rows][::-1]
    bars = ax.barh(labels, values, color=[C[r[2]] for r in rows][::-1])
    ax.set_xscale("log")
    ax.set_xlim(0.004, 30000)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    names = {2000: "2 trillion", 1000: "1 trillion", 709: "709 billion", 569: "569 billion",
             500: "500 billion", 0.01: "10 million"}
    for b, v in zip(bars, values):
        ax.text(v * 1.25, b.get_y() + b.get_height() / 2, names[v], va="center", fontsize=10.5, color=C["ink"])
    ax.set_xlabel("tokens (log scale)")
    ax.set_xticks([0.01, 1, 100, 10000])
    ax.set_xticklabels(["10 million", "1 billion", "100 billion", "10 trillion"])
    ax.minorticks_off()
    bs.titles(fig, "How much text each build used", "Tokens, from the cited papers. The last bar is the made-up team of section 10.")
    bs.save_png(fig, OUT / "tokens.png",
                alt="Bars of token counts on a log scale: Llama 2 pretraining 2 trillion, Code Llama 70B 1 trillion on top, BloombergGPT 709 billion available and 569 billion trained on, Code Llama 7B to 34B 500 billion on top, and the made-up 5,000 runbook pages 10 million",
                caption="Token counts from the BloombergGPT and Code Llama papers. The runbook bar is made up.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tokens_chart()
