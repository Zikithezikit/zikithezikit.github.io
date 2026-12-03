"""Shared look for the blog's charts.

    bs.apply(); fig, ax = plt.subplots(); ...; bs.titles(fig, ...); bs.save_png(fig, path, alt=..)

save_png prints the Markdown image line with the real w and h.
Diagrams are drawn with sketch.py. Covers are photos, not generated.
"""
from pathlib import Path

COLORS = {
    "ink": "#1f2937",
    "muted": "#6b7280",
    "faint": "#9ca3af",
    "grid": "#e5e7eb",
    "line": "#d1d5db",
    "blue": "#2F6BFF",
    "blue_dark": "#1d4fd0",
    "green": "#13805c",
    "gold": "#c4972f",
    "gold_dark": "#8a6a14",
    "red": "#b8473d",
    "gray": "#6b6b6b",
    "light_blue": "#e6eeff",
    "light_green": "#e8fbf3",
    "light_gold": "#fff7dc",
    "light_gray": "#f2f2f2",
    "white": "#ffffff",
}
SERIES = [COLORS[k] for k in ("blue", "green", "gold", "red", "gray")]


def _print_md(path, w, h, alt, caption):
    print(f'![{alt or "ALT TEXT: say what it shows"}]({Path(path).name}){{: w="{w}" h="{h}" .shadow }}')
    print(f"_{caption or 'Caption: what is measured or where it is from.'}_\n")


# ---------- charts (matplotlib) ----------

def apply():
    import matplotlib as mpl
    from cycler import cycler

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": 11,
        "text.color": COLORS["ink"],
        "axes.labelcolor": COLORS["muted"],
        "axes.edgecolor": COLORS["line"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "axes.prop_cycle": cycler(color=SERIES),
        "grid.color": COLORS["grid"],
        "grid.linewidth": 0.8,
        "xtick.color": COLORS["muted"],
        "ytick.color": COLORS["muted"],
        "ytick.left": False,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


def rtl(s):
    """Hebrew text for a chart. shortcut: matplotlib has no bidi, so reverse and restore number and Latin runs."""
    import re
    return re.sub(r"[0-9A-Za-z.,%]+", lambda m: m.group()[::-1], s[::-1])


def titles(fig, title, subtitle=None):
    fig.suptitle(title, x=0.02, ha="left", fontsize=15, fontweight="bold", color=COLORS["ink"])
    if subtitle:
        fig.text(0.02, 0.905, subtitle, ha="left", fontsize=10.5, color=COLORS["muted"])
    fig.tight_layout(rect=(0, 0, 1, 0.9 if subtitle else 0.94))


def save_png(fig, path, alt=None, caption=None, dpi=150):
    import matplotlib.pyplot as plt

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi)
    w, h = (round(v) for v in fig.get_size_inches() * dpi)
    plt.close(fig)
    _print_md(path, w, h, alt, caption)
    return w, h
