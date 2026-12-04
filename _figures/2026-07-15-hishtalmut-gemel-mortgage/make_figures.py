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
WORK_GRANT = 11461                                                   # full "required work" grant, from 1.1.2026
REDUCED_UP_TO, REDUCED, FULL = 7703, 0.0427, 0.1217                  # national + health insurance, employee, 2026
PENSION, PENSION_CREDIT, PENSION_CAP = 0.06, 0.35, 679               # employee share; credit on deposits up to 679 a month


def n(x, d=0):
    return f"{x:,.{d}f}"


def tax(gross, points):
    """Monthly income tax on a salary. shortcut: brackets up to 46,690 only, enough for this post."""
    total, low = 0.0, 0
    for high, rate in BRACKETS:
        total += max(min(gross, high) - low, 0) * rate
        low = high
    return max(total - points * POINT, 0)


def gross_tax(gross):
    return tax(gross, 0)


def insurance(gross):
    """Employee's national insurance and health insurance. shortcut: no ceiling (51,910), fine for these salaries."""
    return min(gross, REDUCED_UP_TO) * REDUCED + max(gross - REDUCED_UP_TO, 0) * FULL


def payslip(gross, points, pension=PENSION):
    """Net pay and its lines. Income tax credits: the points, and 35% of the employee's pension deposit."""
    deposit = gross * pension
    credit = points * POINT + PENSION_CREDIT * min(deposit, PENSION_CAP)
    income_tax = max(gross_tax(gross) - credit, 0)
    ins = insurance(gross)
    return {"tax": income_tax, "insurance": ins, "pension": deposit, "net": gross - income_tax - ins - deposit}


def full_benefit_from(resident, pension):
    """Lowest salary (whole shekels) at which the 2 extra points save the full 484."""
    return next(g for g in range(5000, 20000)
                if payslip(g, resident, pension)["tax"] - payslip(g, resident + 2, pension)["tax"] >= 2 * POINT - 0.005)


def release():
    g = [(m, GRANT[k], m * GRANT[k]) for k, m in (("תומך לחימה", 4), ("לוחם", 28))]
    d = [(m, DEPOSIT[k], m * DEPOSIT[k]) for k, m in (("תומך לחימה", 4), ("לוחם", 28))]
    for name, rows in (("מענק", g), ("פיקדון", d)):
        print(name, " + ".join(f"{m} x {n(a, 2)} = {n(v, 2)}" for m, a, v in rows), "=", n(sum(r[2] for r in rows), 2))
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


def work_grant():
    print(f"\nמענק עבודה נדרשת: {n(WORK_GRANT)} / 6 = {n(WORK_GRANT / 6)} לחודש, / 150 = {n(WORK_GRANT / 150, 1)} ליום עבודה")
    salary = 7500 * 12
    for income in (salary, salary + WORK_GRANT):
        before = 12 * gross_tax(income / 12)
        print(f"הכנסה שנתית {n(income)}: מס לפני זיכויים {n(before, 2)}, "
              f"עם 2.25 נקודות {n(max(before - 2.25 * POINT * 12, 0), 2)}, עם 4.25 נקודות {n(max(before - 4.25 * POINT * 12, 0), 2)}")
    print(f"14% מהמענק: {n(0.14 * WORK_GRANT, 2)}; זיכוי שנתי 4.25 נקודות: {n(4.25 * POINT * 12)}")


def payslips():
    g = 9000
    with_, without = payslip(g, 4.25), payslip(g, 2.25)
    print(f"\nתלוש של {n(g)}: מס לפני זיכויים {n(gross_tax(g), 2)} = {n(7010 * 0.10, 2)} + {n((g - 7010) * 0.14, 2)}")
    print(f"זיכויים: תושב {n(2.25 * POINT, 2)}, פנסיה {n(PENSION_CREDIT * g * PENSION, 2)}, חייל {n(2 * POINT)}")
    print(f"ביטוח לאומי ובריאות: {n(REDUCED_UP_TO * REDUCED, 2)} + {n((g - REDUCED_UP_TO) * FULL, 2)} = {n(insurance(g), 2)}")
    print(f"פנסיה: {n(with_['pension'], 2)}; נטו עם הנקודות {n(with_['net'], 2)}, בלי {n(without['net'], 2)}, הפרש {n(with_['net'] - without['net'], 2)}")
    print("\n| ברוטו | מס בלי הנקודות | מס עם הנקודות | ביטוח לאומי | נטו | ההטבה |\n|---|---|---|---|---|---|")
    for g in (7000, 9000, 10685, 12000, 15000):
        a, b = payslip(g, 2.25), payslip(g, 4.25)
        print(f"| {n(g)} ₪ | {n(a['tax'])} ₪ | {n(b['tax'])} ₪ | {n(b['insurance'])} ₪ | {n(b['net'])} ₪ | {n(a['tax'] - b['tax'])} ₪ |")
    for who, resident in (("גבר", 2.25), ("אישה", 2.75)):
        print(f"{who}: ההטבה המלאה משכר של {n(full_benefit_from(resident, 0))} בלי פנסיה, {n(full_benefit_from(resident, PENSION))} עם פנסיה")
    assert full_benefit_from(2.25, 0) == 9350 and full_benefit_from(2.75, 0) == 10168   # the Tax Authority's two figures


def fund_vs_salary():
    g, boss = 12000, 900
    extra_tax = gross_tax(g + boss) - gross_tax(g)
    extra_ins = insurance(g + boss) - insurance(g)
    print(f"\n900 ₪ כשכר במקום הפקדה: מס {n(extra_tax, 2)}, ביטוח לאומי ובריאות {n(extra_ins, 2)}, נשאר {n(boss - extra_tax - extra_ins, 2)}")


def withdraw():
    start, years, ret, cpi = 50000, 6, 0.04, 0.025
    value, indexed = start * (1 + ret) ** years, start * (1 + cpi) ** years
    real = value - indexed
    print(f"\nמשיכה: {n(start)} אחרי {years} שנים ב-{ret:.0%}: {n(value, 2)}; סכום מתואם למדד: {n(indexed, 2)}; "
          f"רווח ריאלי {n(real, 2)}; מס 25% {n(real * 0.25, 2)}; נשאר {n(value - real * 0.25, 2)}; "
          f"25% מהרווח הנומינלי: {n((value - start) * 0.25, 2)}")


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
    r = 1.04 ** (1 / 12) - 1
    print(f"ריבית חודשית ב-4% בשנה: {r:.4%}")
    balance = 20000
    print("| חודש | יתרה בתחילת החודש | תשואה | הפקדה | יתרה בסוף החודש |\n|---|---|---|---|---|")
    for m in (1, 2, 3):
        gain = balance * r
        print(f"| {m} | {n(balance, 2)} ₪ | {n(gain, 2)} ₪ | 2,200 ₪ | {n(balance + gain + 2200, 2)} ₪ |")
        balance += gain + 2200
    full, net = grow(20000, 2200, 9, 0.04, extra=31158), grow(20000, 2200, 9, 0.033, extra=31158)
    print(f"9 שנים: 4% {n(full)}, אחרי דמי ניהול של 0.7% (3.3%) {n(net)}, הפרש {n(full - net)}")


def chart():
    import matplotlib.pyplot as plt
    import numpy as np

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x = np.arange(4000, 16001, 50)
    for pension, color, label in ((0, "blue", "בלי הפקדה לפנסיה: 484 ₪ משכר של 9,350 ₪"),
                                  (PENSION, "gold", "עם הפקדה של 6% לפנסיה: 484 ₪ משכר של 10,685 ₪")):
        y = [payslip(g, 2.25, pension)["tax"] - payslip(g, 4.25, pension)["tax"] for g in x]
        ax.plot(x, y, color=bs.COLORS[color], lw=2.4, label=bs.rtl(label))
    ax.axhline(484, color=bs.COLORS["faint"], lw=1, ls="--")
    ax.legend(loc="lower right")
    ax.set_xticks(range(4000, 16001, 2000), [n(v) for v in range(4000, 16001, 2000)])
    ax.set_yticks([0, 100, 200, 300, 400, 484])
    ax.set_ylim(-15, 540)
    ax.set_xlabel(bs.rtl("שכר ברוטו בחודש, בשקלים"))
    ax.set_ylabel(bs.rtl("המס שנחסך בחודש, בשקלים"))
    fig.suptitle(bs.rtl("כמה שוות 2 נקודות הזיכוי, לפי השכר"), x=0.98, ha="right", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    bs.save_png(fig, OUT / "credit-points.png",
                alt="שני קווים של המס שנחסך בחודש לפי השכר. בלי פנסיה הקו מגיע ל-484 ₪ בשכר של 9,350 ₪. עם הפקדה של 6% לפנסיה הוא מגיע לשם רק בשכר של 10,685 ₪",
                caption="חישוב שלי לגבר, לפי מדרגות המס ושווי נקודת הזיכוי של 2026.")


if __name__ == "__main__":
    release()
    work_grant()
    child_savings()
    points()
    payslips()
    fund()
    fund_vs_salary()
    withdraw()
    growth()
    chart()
