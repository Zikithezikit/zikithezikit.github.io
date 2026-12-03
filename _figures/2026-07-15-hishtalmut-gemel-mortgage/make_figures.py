"""Numbers and the chart for the discharged-soldiers post.
Run: python3 _figures/2026-07-15-hishtalmut-gemel-mortgage/make_figures.py

Amounts are the official ones for 2026 (grant and deposit: October 2026). The salaries, the saver
and the yearly returns are made up or assumed, and the post says so.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402

OUT = ROOT / "assets" / "images" / HERE.name

GRANT = {"לוחם": 687.61, "תומך לחימה": 572.60, "אחר": 457.58}      # shekels per month of service
DEPOSIT = {"לוחם": 994.41, "תומך לחימה": 828.67, "אחר": 662.94}
POINT = 242                                                          # one credit point, per month, 2026
BRACKETS = [(7010, 0.10), (10060, 0.14), (19000, 0.20), (25100, 0.31), (46690, 0.35)]


def n(x, d=0):
    return f"{x:,.{d}f}"


def tax(gross, points):
    """Monthly income tax on a salary. shortcut: brackets up to 46,690 only, enough for this post."""
    total, low = 0.0, 0
    for high, rate in BRACKETS:
        total += max(min(gross, high) - low, 0) * rate
        low = high
    return max(total - points * POINT, 0)


def release():
    print("| מי | מענק שחרור | פיקדון אישי | ביחד |\n|---|---|---|---|")
    rows = [("לוחם, 32 חודשים (4 מהם הכשרה)", [("תומך לחימה", 4), ("לוחם", 28)]),
            ("תומך לחימה, 32 חודשים (2 מהם הכשרה)", [("אחר", 2), ("תומך לחימה", 30)]),
            ("חיילת בתפקיד אחר, 24 חודשים", [("אחר", 24)])]
    for name, parts in rows:
        g = round(sum(GRANT[k] * m for k, m in parts))  # rounded first, so the row adds up
        d = round(sum(DEPOSIT[k] * m for k, m in parts))
        print(f"| {name} | {n(g)} ₪ | {n(d)} ₪ | {n(g + d)} ₪ |")


def child_savings():
    # born June 2005: 20 retroactive months (May 2015 to December 2016), then January 2017 to June 2023
    months = 6 * 12 + 6
    state = 20 * 50 + months * 50 + 500 + 500
    doubled = state + months * 50
    assert (state, doubled) == (5900, 9800)
    print(f"\nחיסכון לכל ילד: {months} חודשים, המדינה {n(state)} ₪, עם הכפלה {n(doubled)} ₪")
    old = 116 * 252
    print(f"הגרסה הישנה של הפוסט הניחה {n(old)} ₪ הפקדות (116 ₪ כפול 252 חודשים)")


def points():
    assert round(tax(9350, 4.25)) == 0 and tax(9360, 4.25) > 0   # the Tax Authority's figure for a man with 2 points
    print("\n| שכר ברוטו | מס לפני נקודות | מס עם 2.25 נקודות | מס עם 4.25 נקודות | ההטבה בחודש |\n|---|---|---|---|---|")
    for gross in (6000, 8000, 9350, 12000, 22000):
        a, b = tax(gross, 2.25), tax(gross, 4.25)
        print(f"| {n(gross)} ₪ | {n(tax(gross, 0))} ₪ | {n(a)} ₪ | {n(b)} ₪ | {n(a - b)} ₪ |")
    print(f"מקסימום ל-36 חודשים: {n(36 * 2 * POINT)} ₪")


def fund():
    print("\n| שכר ברוטו | אתם, 2.5% | המעסיק, 7.5% | ביחד בחודש | הפקדות ב-6 שנים |\n|---|---|---|---|---|")
    for gross in (9000, 12000, 15712):
        me, boss = gross * 0.025, gross * 0.075
        print(f"| {n(gross)} ₪ | {n(me, 1)} ₪ | {n(boss, 1)} ₪ | {n(me + boss, 1)} ₪ | {n((me + boss) * 72)} ₪ |")


def grow(start, monthly, years, yearly, extra=0, extra_month=60):
    """Balance after monthly deposits at a fixed yearly return; extra is added once after extra_month months."""
    r = (1 + yearly) ** (1 / 12) - 1
    balance = start
    for m in range(1, years * 12 + 1):
        balance = balance * (1 + r) + monthly
        if m == extra_month:
            balance += extra
    return balance


def growth():
    assert round(grow(10000, 0, 1, 0.04)) == 10400
    print("\n| שנים | הופקד | בלי תשואה | 4% בשנה | 7% בשנה |\n|---|---|---|---|---|")
    for years in (3, 6, 9):
        put = 20000 + 2200 * years * 12 + (31158 if years > 5 else 0)
        cells = [n(grow(20000, 2200, years, y, extra=31158)) for y in (0, 0.04, 0.07)]
        assert cells[0] == n(put)
        print(f"| {years} | {n(put)} ₪ | {cells[0]} ₪ | {cells[1]} ₪ | {cells[2]} ₪ |")
    print(f"20,000 ₪ בלי הפקדות, 9 שנים ב-4%: {n(grow(20000, 0, 9, 0.04))} ₪")


def chart():
    import matplotlib.pyplot as plt
    import numpy as np

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x = np.arange(4000, 16001, 50)
    y = [tax(g, 2.25) - tax(g, 4.25) for g in x]
    ax.plot(x, y, color=bs.COLORS["blue"], lw=2.4)
    ax.axhline(484, color=bs.COLORS["faint"], lw=1, ls="--")
    ax.annotate(bs.rtl("מ-9,350 ₪: 484 ₪ בחודש"), (9350, 484), (10200, 400), color=bs.COLORS["ink"],
                arrowprops={"arrowstyle": "-", "color": bs.COLORS["faint"]})
    ax.annotate(bs.rtl("עד 5,445 ₪ אין מס, ואין הטבה"), (5445, 0), (6900, 40), color=bs.COLORS["ink"],
                arrowprops={"arrowstyle": "-", "color": bs.COLORS["faint"]})
    ax.set_xticks(range(4000, 16001, 2000), [n(v) for v in range(4000, 16001, 2000)])
    ax.set_yticks([0, 100, 200, 300, 400, 484])
    ax.set_ylim(-15, 540)
    ax.set_xlabel(bs.rtl("שכר ברוטו בחודש, בשקלים"))
    ax.set_ylabel(bs.rtl("המס שנחסך בחודש, בשקלים"))
    fig.suptitle(bs.rtl("כמה שוות 2 נקודות הזיכוי, לפי השכר"), x=0.98, ha="right", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    bs.save_png(fig, OUT / "credit-points.png",
                alt="קו של המס שנחסך בחודש לפי השכר: אפס עד 5,445 ₪, עולה עד 484 ₪ בשכר של 9,350 ₪, ומשם נשאר קבוע",
                caption="חישוב שלי לגבר, לפי מדרגות המס ושווי נקודת הזיכוי של 2026.")


if __name__ == "__main__":
    release()
    child_savings()
    points()
    fund()
    growth()
    chart()
