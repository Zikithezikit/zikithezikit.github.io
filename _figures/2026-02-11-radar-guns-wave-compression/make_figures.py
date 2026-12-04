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


def mixer(gate=0.05, carrier=200_000, df=4_475, rate=2_000_000):
    """Scale model of the gun's mixer: sent wave times echo, low-pass, count rising zero crossings.
    The carrier is 200 kHz, not 24.150 GHz, so a laptop can sample it. The shift is the real 4,475 Hz."""
    import numpy as np

    t = np.arange(int(gate * rate)) / rate
    sent = np.cos(2 * np.pi * carrier * t)
    echo = 0.2 * np.cos(2 * np.pi * (carrier + df) * t)
    mixed = sent * echo                                   # 4,475 Hz and 404,475 Hz together
    beat = np.convolve(mixed, np.ones(10) / 10, "same")   # average over one carrier period: keeps the slow part
    count = int(np.sum((beat[:-1] < 0) & (beat[1:] >= 0)))
    return t, mixed, beat, count


def beat_chart():
    """Half a millisecond of the mixer output, and the beat that is left after the low-pass."""
    import matplotlib.pyplot as plt

    gate = 0.05
    t, mixed, beat, count = mixer(gate)
    hz = count / gate
    kmh = hz * 299_792_458 / (2 * 24.150e9) * 3.6
    print(f"mixer model: {count} cycles in {gate * 1000:.0f} ms = {hz:,.0f} Hz = {kmh:.2f} km/h")
    assert count in (223, 224)

    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.4))
    n = 2000                                              # 1 ms
    ax.plot(t[10:n] * 1000, mixed[10:n], color=C["line"], lw=1, label="sent wave × echo")
    ax.plot(t[10:n] * 1000, beat[10:n], color=C["blue"], lw=2.4, label="after the low-pass: the beat")
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("mixer output")
    ax.set_xlim(0, 1)
    ax.legend(loc="upper right", ncol=2)
    ax.set_ylim(-0.24, 0.3)
    bs.titles(fig, "The beat inside the mixer output",
              "Scale model: 200 kHz carrier, echo 4,475 Hz higher. One millisecond holds about 4.5 beats.")
    bs.save_png(fig, OUT / "beat.png",
                alt="One millisecond of a simulated mixer output: a fast oscillation whose centre line rises and falls about 4.5 times, and that centre line drawn on top as a smooth wave, the beat",
                caption="My simulation, a scale model with a 200 kHz carrier. Not a recording of a real gun.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    angle_chart()
    beat_chart()
