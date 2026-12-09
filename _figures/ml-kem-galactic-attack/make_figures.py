"""Figures for the ml-kem-galactic-attack post. Run: python3 _figures/ml-kem-galactic-attack/make_figures.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402
from sketch import Sketch  # noqa: E402

OUT = ROOT / "assets" / "images" / "ml-kem-galactic-attack"

# log2 of each count. The post gives the source next to each number.
KNOWN_QUANTUM = 107              # core-SVP estimate for Kyber512, quantum
UNIVERSE = 120 * math.log2(10)   # 10^120 operations
REVIEW_FLOOR = 1000              # the review group's "far below its cost" figure
SAMPLER_RANK = 52 * 5 * 5 * 8    # log2 of n^(52 k^2) at n = 256, k = 5
GRAM_ENTRIES = 2 * SAMPLER_RANK  # a Gram matrix of that rank has rank^2 entries
PROOF_STARTS = 29                # log2 of the smallest ring degree in the machine-checked statement


def sampler_exponent(log_rank):
    """log2 of D^(4 log D + 4 log log 4D) for a lattice of rank D = 2^log_rank."""
    return log_rank * (4 * log_rank + 4 * math.log2(log_rank + 2))


def dense_row():
    import matplotlib.pyplot as plt

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    xs = list(range(0, 41))
    for y in (0, 9, 18):
        ax.plot(xs, [y] * len(xs), lw=0, marker="o", ms=4.5,
                color=bs.COLORS["blue"] if y == 9 else bs.COLORS["faint"])
    # one cell of the lattice, and a square of the same area
    ax.add_patch(plt.Rectangle((4, 0), 1, 9, fc=bs.COLORS["light_gold"], ec=bs.COLORS["gold_dark"], lw=1.6))
    ax.text(4.5, -1.2, "one cell: 1 × 9", ha="center", va="top", color=bs.COLORS["gold_dark"])
    ax.add_patch(plt.Rectangle((15, 3), 3, 3, fc=bs.COLORS["light_green"], ec=bs.COLORS["green"], lw=1.6))
    ax.text(16.5, -1.2, "the same area: 3 × 3", ha="center", va="top", color=bs.COLORS["green"])
    # spacing inside a row and between rows
    ax.plot([28, 29], [9, 9], color=bs.COLORS["red"], lw=3)
    ax.annotate("1 apart inside a row", (28.5, 9.3), (28.5, 12.6), ha="center", color=bs.COLORS["red"],
                arrowprops={"arrowstyle": "-", "color": bs.COLORS["red"]})
    ax.plot([36, 36], [0, 9], color=bs.COLORS["muted"], lw=1.6)
    ax.text(36.6, 4.5, "9", color=bs.COLORS["muted"], va="center")
    ax.set_xlim(-1, 41)
    ax.set_ylim(-3.8, 20)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("bottom", "left"):
        ax.spines[side].set_visible(False)
    bs.titles(fig, "A lattice with a dense piece",
              "Each point owns 9 units of area, a typical spacing of 3. Along the blue row the spacing is 1.")
    bs.save_png(fig, OUT / "dense-row.png",
                alt="A lattice of points in three rows. Inside a row the points are 1 apart and the rows are 9 apart. "
                    "One cell is a 1 by 9 rectangle, the same area as a 3 by 3 square, so the typical spacing is 3 "
                    "and a row is 3 times denser than the lattice",
                caption="The lattice with basis (1, 0) and (0, 9). One row is its destabilising sublattice.")


def cost_ladder():
    import matplotlib.pyplot as plt

    rows = [
        ("Best known quantum attack\non ML-KEM-512", KNOWN_QUANTUM, r"$2^{107}$", "blue"),
        ("Every operation the universe\nhas had time to perform", UNIVERSE, r"$2^{399}$", "gray"),
        ("The reviewers' floor for the\nnew attack on ML-KEM-512", REVIEW_FLOOR, r"more than $2^{1{,}000}$", "gold"),
        ("Rank of one lattice the new\nattack has to sample from", SAMPLER_RANK, r"more than $2^{10{,}400}$", "gold"),
        ("Numbers in the table that\ndescribes that lattice", GRAM_ENTRIES, r"more than $2^{20{,}800}$", "gold"),
        ("The paper's bound for\none sample at that rank", sampler_exponent(SAMPLER_RANK), r"about $2^{433{,}000{,}000}$", "red"),
    ]
    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ys = list(range(len(rows)))[::-1]
    for y, (label, exp, text, color) in zip(ys, rows):
        ax.barh(y, exp, color=bs.COLORS[color], height=0.56)
        if exp > 1e7:
            ax.text(exp / 1.35, y, text, va="center", ha="right", color="white", fontsize=12)
        else:
            ax.text(exp * 1.3, y, text, va="center", color=bs.COLORS["ink"], fontsize=12)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], color=bs.COLORS["ink"])
    ax.set_xscale("log")
    ax.set_xlim(30, 1.2e9)
    ax.set_xticks([100, 1e4, 1e6, 1e8])
    ax.set_xticklabels(["100", "10,000", "1 million", "100 million"])
    ax.minorticks_off()
    ax.set_xlabel("the exponent of 2, on a logarithmic axis")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    bs.titles(fig, "ML-KEM-512: the exponents",
              "Each bar is an exponent of 2. The bars would not fit on a linear axis.")
    bs.save_png(fig, OUT / "cost-ladder.png",
                alt="Six exponents of 2 on a logarithmic axis. The best known quantum attack on ML-KEM-512 is 2 to the 107. "
                    "Every operation the universe has had time to perform is 2 to the 399. The reviewers' floor for the new "
                    "attack is above 2 to the 1,000. One lattice the new attack samples from has rank above 2 to the 10,400, "
                    "its table of numbers has more than 2 to the 20,800 entries, and the paper's bound for one sample at that "
                    "rank is about 2 to the 433,000,000",
                caption="Exponents from the Kyber specification, Lloyd, the review group's statement and the paper.")


def crossover():
    import matplotlib.pyplot as plt

    es = [e / 4 for e in range(8 * 4, 40 * 4 + 1)]
    printed = [sampler_exponent(52 * 25 * e) for e in es]          # one sample at rank n^(52*25)
    known = [KNOWN_QUANTUM * 2 ** (e - 8) for e in es]             # 107 bits at n = 256, scaled with n
    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(es, printed, color=bs.COLORS["red"], lw=2.4)
    ax.plot(es, known, color=bs.COLORS["blue"], lw=2.4)
    ax.set_yscale("log")
    ax.set_ylim(40, 1e12)
    ax.set_xlim(7.5, 40)
    ax.set_xticks([8, 12, 16, 20, 24, 28, 32, 36, 40])
    ax.set_xticklabels(["256", "4,096", "65,536", r"$2^{20}$", r"$2^{24}$", r"$2^{28}$", r"$2^{32}$", r"$2^{36}$", r"$2^{40}$"])
    ax.set_yticks([100, 1e4, 1e6, 1e8, 1e10, 1e12])
    ax.set_yticklabels(["100", "10,000", "1 million", "100 million", "10 billion", "1 trillion"])
    ax.minorticks_off()
    ax.set_xlabel("ring degree n (ML-KEM uses 256)")
    ax.set_ylabel("exponent of 2 in the cost")
    cross = next(e for e, p, k in zip(es, printed, known) if k >= p)
    ax.axvline(PROOF_STARTS, color=bs.COLORS["gold_dark"], lw=1.4, ls=(0, (4, 3)))
    ax.plot([8], [printed[0]], marker="o", ms=7, color=bs.COLORS["red"])
    ax.plot([8], [known[0]], marker="o", ms=7, color=bs.COLORS["blue"])
    ax.plot([cross], [sampler_exponent(52 * 25 * cross)], marker="o", ms=7, color=bs.COLORS["ink"])
    ax.text(8.6, 2.2e10, "new algorithm, the paper's bound for one sample:\nabout 433 million at n = 256",
            color=bs.COLORS["red"], va="bottom")
    ax.text(11.4, 190, "attacks known today:\n107 at n = 256", color=bs.COLORS["blue"], va="center")
    ax.text(PROOF_STARTS - 0.5, 2.5e4, "the machine-checked\nstatement starts at\n" + r"n = $2^{29}$",
            color=bs.COLORS["gold_dark"], va="center", ha="right")
    ax.text(cross + 0.6, 3e8, "the curves cross\nnear n = " + rf"$2^{{{cross:.0f}}}$", color=bs.COLORS["ink"], va="center")
    bs.titles(fig, "Where a quasi-polynomial bound overtakes an exponential one",
              "An ML-KEM-512 that keeps its shape while the ring degree grows. Both axes are logarithmic.")
    bs.save_png(fig, OUT / "crossover.png",
                alt="Two curves of the cost exponent against the ring degree. Attacks known today start at 107 for degree 256 and "
                    "double with every doubling of the degree. The paper's bound for one sample starts near 433 million and "
                    f"grows slowly. They cross near a degree of 2 to the {cross:.0f}, about 19 billion. A dashed line marks "
                    "2 to the 29, where the machine-checked statement starts",
                caption="My estimate from the paper's rank bound and sampler bound and the Kyber specification's quantum core-SVP figure.")
    return cross


def pipeline():
    s = Sketch()
    s.text(0, 0, 960, 34, "The attack as a chain", size=22, bold=True)
    s.text(0, 34, 960, 26, "blue steps run on an ordinary computer, the amber step needs a quantum one", size=14, color="muted")
    a = s.box(20, 90, 200, 96, "<b>Module-LWE</b><br><small>public A and b = As + e<br>ML-KEM-512: 2 + 2<br>polynomials</small>", "neutral")
    b = s.box(260, 90, 200, 96, "<b>embedding lattice</b><br><small>one more polynomial:<br>2 + 2 + 1 = 5<br>in every vector</small>", "main")
    c = s.box(500, 90, 200, 96, "<b>canonical filtration</b><br><small>find the piece that is<br>denser than the rest</small>", "main")
    d = s.box(740, 90, 200, 96, "<b>s and e</b><br><small>read from a vector<br>of that piece</small>", "data")
    s.arrow(a, b)
    s.arrow(b, c)
    s.arrow(c, d)
    f = s.box(500, 250, 200, 110, "<b>integral forms</b><br><small>on lattices built from<br>tensor products of<br>the embedding lattice</small>", "main")
    g = s.box(500, 424, 200, 110, "<b>Gaussian sampler</b><br><small>on the dual of an<br>integral lattice of rank D:<br>bound: about D<sup>4 log D</sup> steps</small>", "amber")
    s.arrow(f, c, side="up")
    s.arrow(g, f, side="up")
    s.text(716, 250, 230, 110, "the ring's structure is used<br>here: a tower of rings,<br>each half the degree", size=14, color="blue", align="left")
    s.text(716, 424, 230, 110, "the only quantum step:<br>a hidden-subgroup search<br>for vectors of length one", size=14, color="amber", align="left")
    s.text(250, 250, 236, 110, "ML-KEM-512:<br>rank above 256<sup>1,300</sup>,<br>which is 2<sup>10,400</sup>", size=14, color="red", align="right")
    s.text(250, 424, 236, 110, "ML-KEM-512:<br>the bound is about<br>2<sup>433,000,000</sup> steps a sample", size=14, color="red", align="right")
    s.save(HERE / "pipeline.drawio", OUT / "pipeline.png",
           alt="A chain of four boxes: a Module-LWE instance, the embedding lattice with one more polynomial, the canonical filtration "
               "that finds the dense piece, and the secret read from it. Under the filtration box are two more: integral forms on "
               "lattices built from tensor products, of rank above 2 to the 10,400 for ML-KEM-512, and under that the quantum Gaussian "
               "sampler, whose bound at that rank is about 2 to the 433,000,000 steps for one sample",
           caption="The structure of the paper's algorithm for finding the Module-LWE secret.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    dense_row()
    cost_ladder()
    print("crossover at log2 n =", crossover())
    pipeline()
