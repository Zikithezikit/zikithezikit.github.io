"""Tables and the chart for the broker post. Run: python3 _figures/2026-07-15-broker-stock-trading-israel/make_figures.py

Prices are book rates checked in December 2026: Supermarker for everything except Psagot (Financa),
and the Interactive Brokers price pages. The investor (2,000 shekels a month) is made up.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402

OUT = ROOT / "assets" / "images" / HERE.name

USD = 3.26       # shekels per dollar, an assumption
BUY = 2000       # shekels per month
AVG = BUY * 6.5  # average holding over the first year: (1 + 2 + ... + 12) / 12 months of deposits

# name, percent per trade, minimum in shekels, custody percent a year, monthly fee after the waiver,
# US trade minimum in dollars, currency conversion percent
ACCOUNTS = [
    ("פסגות טרייד", 0.06, 2.00, 0.0, 0, 6.0, None),  # no conversion price in the source
    ("IBI טרייד", 0.08, 2.35, 0.0, 15, 7.5, 0.7),
    ("אלטשולר שחם טרייד", 0.07, 2.90, 0.0, 0, 6.0, 0.7),
    ("אקסלנס טרייד", 0.07, 3.00, 0.0, 15, 5.0, 0.54),
    ("מיטב טרייד", 0.08, 4.65, 0.0, 15, 7.5, 0.7),
    ("בנק הפועלים", 0.40, 20.0, 0.6, 0, 20.0, 0.42),
    ("בנק דיסקונט", 0.40, 25.0, 0.8, 0, 23.5, 0.44),
    ("בנק לאומי", 0.40, 26.0, 0.6, 0, 24.0, 0.43),
    ("מזרחי טפחות", 0.52, 45.0, 0.7, 0, 25.0, 0.40),
]


def fee(amount, pct, minimum):
    return max(amount * pct / 100, minimum)


def n(x, d=0):
    return f"{x:,.{d}f}"


def tables():
    print("| חשבון | עמלה על 500 ₪ | באחוזים | הסכום שממנו משלמים את האחוז |\n|---|---|---|---|")
    for name, pct, minimum, *_ in ACCOUNTS:
        f = fee(500, pct, minimum)
        print(f"| {name} | {n(f, 2)} ₪ | {n(f / 5, 2)}% | {n(minimum / pct * 100)} ₪ |")

    print("\n| חשבון | 12 עמלות קנייה | דמי משמרת | שנה ראשונה |\n|---|---|---|---|")
    for name, pct, minimum, custody, *_ in ACCOUNTS:
        trades = 12 * fee(BUY, pct, minimum)
        keep = AVG * custody / 100
        print(f"| {name} | {n(trades)} ₪ | {n(keep)} ₪ | {n(trades + keep)} ₪ |")
    # after the waiver the monthly fee is offset against commissions, so a month costs the larger of the two
    print(f"\nאחרי הפטור, עם דמי טיפול של 15 ₪: {n(12 * max(15, fee(BUY, 0.08, 4.65)))} ₪ בשנה")

    # the same 2,000 shekels a month into a fund listed in New York
    dollars = BUY / USD
    ib_trade = min(max(0.005 * dollars / 100, 1.0), 0.01 * dollars)  # a $100 share; $0.005 a share, $1 to 1%
    ib_fx = max(dollars * 0.00002, 2.0)
    assert ib_trade == 1.0 and ib_fx == 2.0
    print(f"\n{BUY} ₪ = ${n(dollars, 1)}")
    print("| איפה | בחודש | בשנה |\n|---|---|---|")
    print(f"| אינטראקטיב ברוקרס, המרה כל חודש | ${n(ib_trade + ib_fx)} = {n((ib_trade + ib_fx) * USD, 2)} ₪ | {n(12 * (ib_trade + ib_fx) * USD)} ₪ |")
    print(f"| אינטראקטיב ברוקרס, המרה פעם ברבעון | | {n((12 * ib_trade + 4 * ib_fx) * USD)} ₪ |")
    for name, _, _, custody, _, us_min, fx in ACCOUNTS:
        if name in ("אלטשולר שחם טרייד", "בנק לאומי"):
            pct_us = 0.3 if custody else 0  # banks charge a percent; houses charge a cent a share, so the minimum
            custody_us = 0.8 if custody else 0
            month = max(dollars * pct_us / 100, us_min) * USD + BUY * fx / 100
            print(f"| {name} | {n(month, 2)} ₪ | {n(12 * month + AVG * custody_us / 100)} ₪ |")


def rtl(s):
    """shortcut: matplotlib has no bidi, so reverse the string and restore number and Latin runs."""
    return re.sub(r"[0-9A-Za-z.,%]+", lambda m: m.group()[::-1], s[::-1])


def chart():
    import matplotlib.pyplot as plt
    import numpy as np

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = np.geomspace(200, 20000, 300)
    for name, color in (("בנק לאומי", "red"), ("מיטב טרייד", "gold"), ("פסגות טרייד", "blue")):
        _, pct, minimum, *_ = next(a for a in ACCOUNTS if a[0] == name)
        ax.plot(x, np.maximum(x * pct / 100, minimum) / x * 100, color=bs.COLORS[color], lw=2.2,
                label=rtl(f"{name}: {pct}%, מינימום {minimum:g} ₪"))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([200, 500, 1000, 2000, 5000, 10000, 20000], ["200", "500", "1,000", "2,000", "5,000", "10,000", "20,000"])
    ax.set_yticks([0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10], ["0.05%", "0.1%", "0.2%", "0.5%", "1%", "2%", "5%", "10%"])
    ax.minorticks_off()
    ax.set_xlabel(rtl("גודל העסקה בשקלים"))
    ax.set_ylabel(rtl("העמלה כאחוז מהעסקה"))
    ax.legend(loc="upper right")
    fig.suptitle(rtl("בעסקה קטנה משלמים את המינימום, לא את האחוז"), x=0.98, ha="right", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    bs.save_png(fig, OUT / "minimum-fee.png",
                alt="שלושה קווים של העמלה כאחוז מגודל העסקה: בעסקאות קטנות האחוז גבוה ויורד, ומסכום מסוים הוא נשאר קבוע",
                caption="חישוב שלי לפי תעריפי הספר שבטבלה. שני הצירים לוגריתמיים.")


if __name__ == "__main__":
    tables()
    chart()
