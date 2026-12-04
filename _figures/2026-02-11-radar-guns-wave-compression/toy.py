"""Numbers for the radar gun post. Prints every figure used in the text."""
from math import cos, radians, atan, degrees

C = 299_792_458            # m/s, exact (CODATA)
MPH = 0.44704              # m/s per mph, exact by definition
KMH = 1 / 3.6              # m/s per km/h

BANDS = [                  # GHz, from the Arkansas training plan
    ("X", 10.525),
    ("K", 24.150),
    ("Ka (low end)", 33.4),
    ("Ka (high end)", 36.0),
]


def shift(v, f0):
    """Two-way Doppler shift, small-v form: 2 v f0 / c."""
    return 2 * v * f0 / C


def shift_exact(v, f0):
    """Moving mirror, exact: f0 (c+v)/(c-v) - f0."""
    return f0 * (C + v) / (C - v) - f0


def speed(df, f0):
    return df * C / (2 * f0)


v = 100 * KMH
f0 = 24.150e9

print("## Case: K band, 100 km/h, head on")
print(f"v = {v:.3f} m/s")
print(f"wavelength = {C / f0 * 100:.3f} cm")
df = shift(v, f0)
print(f"delta f (2 v f0 / c) = {df:.1f} Hz")
print(f"delta f exact        = {shift_exact(v, f0):.1f} Hz")
print(f"relative difference  = {(shift_exact(v, f0) - df) / df:.2e}")
print(f"v / c                = {v / C:.2e}")
print(f"f0 * (1 + v/c) = f0 + {f0 * v / C:.1f} Hz (one way)")
print(f"back to speed        = {speed(df, f0) / KMH:.3f} km/h")
print(f"shift / f0           = {df / f0:.2e}")

print()
print("## Bands at 100 km/h")
print("| band | f0 (GHz) | shift at 100 km/h (Hz) | Hz per km/h | Hz per mph |")
print("|---|---:|---:|---:|---:|")
for name, g in BANDS:
    f = g * 1e9
    print(f"| {name} | {g} | {shift(v, f):,.0f} | {shift(KMH, f):.1f} | {shift(MPH, f):.1f} |")

print()
print("## Cosine effect, K band, true speed 100 km/h")
print("| angle | cos | shift (Hz) | reading (km/h) | low by (km/h) |")
print("|---:|---:|---:|---:|---:|")
for a in (0, 5, 10, 20, 30, 45, 60):
    k = cos(radians(a))
    d = shift(v * k, f0)
    r = speed(d, f0) / KMH
    print(f"| {a} | {k:.4f} | {d:,.0f} | {r:.1f} | {max(0.0, 100 - r):.1f} |")

print()
print("## Gun 5 m beside the lane, car 30 m down the road (made up)")
a = degrees(atan(5 / 30))
k = cos(radians(a))
d = shift(v * k, f0)
print(f"angle = {a:.1f} deg, cos = {k:.4f}")
print(f"shift = {d:,.0f} Hz, reading = {speed(d, f0) / KMH:.1f} km/h")

assert abs(speed(df, f0) / KMH - 100) < 1e-9

print()
print("## Counting wavelengths")
lam = C / f0
print(f"wavelength = {lam * 1000:.3f} mm, half = {lam / 2 * 1000:.3f} mm")
print(f"beats per second = v / (lambda/2) = {v / (lam / 2):,.0f}")
print(f"car travel per beat = {lam / 2 * 1000:.2f} mm; beats per metre = {2 / lam:.1f}")

print()
print("## The counter: cycles in a gate")
per_kmh, per_mph = shift(KMH, f0), shift(MPH, f0)
for gate in (0.05, 0.25):
    n = df * gate
    lo, hi = int(n), int(n) + 1
    print(f"gate {gate * 1000:.0f} ms: {n:.2f} cycles -> counts {lo} or {hi} -> "
          f"{lo / gate:,.0f} or {hi / gate:,.0f} Hz -> {speed(lo / gate, f0) / KMH:.2f} or {speed(hi / gate, f0) / KMH:.2f} km/h; "
          f"one count = {1 / gate:.0f} Hz = {speed(1 / gate, f0) / KMH:.2f} km/h")
print(f"gate for one count = 1 km/h: {1000 / per_kmh:.1f} ms; = 1 mph: {1000 / per_mph:.1f} ms")
print(f"car travel in 50 ms at 100 km/h: {v * 0.05:.2f} m")
print("| window | cycles at 100 km/h | one count (Hz) | one count (km/h) | car travel (m) |")
print("|---:|---:|---:|---:|---:|")
for ms in (10, 22.3, 50, 250):
    g = ms / 1000
    print(f"| {ms:g} ms | {df * g:,.1f} | {1 / g:,.1f} | {speed(1 / g, f0) / KMH:.2f} | {v * g:.2f} |")
print(f"X band, one count = 1 km/h: {1000 / shift(KMH, 10.525e9):.1f} ms")
print(f"sum frequency in the mixer: {2 * f0 + df:,.0f} Hz")

print()
print("## The tone the operator hears (K band)")
for kmh in (50, 100, 150):
    print(f"{kmh} km/h -> {shift(kmh * KMH, f0):,.0f} Hz")

print()
print("## Beam width = 2 d tan(angle / 2), feet")
from math import tan
for ang, plan in ((18, (80, 160, 320)), (11.5, (50, 100, 200))):
    for d, p in zip((250, 500, 1000), plan):
        w = 2 * d * tan(radians(ang / 2))
        print(f"| {ang}° | {d:,} ft | {w:.0f} ft | {p} ft | {w * 0.3048:.0f} m |")
print(f"18° at 250 ft: {2 * 250 * tan(radians(9)) * 0.3048:.1f} m wide, {2 * 250 * tan(radians(9)) * 0.3048 / 3.7:.1f} lanes of 3.7 m")

print()
print("## Moving radar: patrol 90 km/h, oncoming target 100 km/h (made up)")
patrol, target = 90, 100
high = shift((patrol + target) * KMH, f0)
low = shift(patrol * KMH, f0)
print(f"high Doppler = {high:,.0f} Hz, low Doppler = {low:,.0f} Hz, difference = {high - low:,.0f} Hz -> {speed(high - low, f0) / KMH:.1f} km/h")
low_bad = shift(patrol * KMH * cos(radians(10)), f0)
print(f"ground return 10° off axis: low = {low_bad:,.0f} Hz -> patrol {speed(low_bad, f0) / KMH:.1f} km/h, "
      f"target {speed(high - low_bad, f0) / KMH:.1f} km/h")
assert abs(speed(high - low, f0) / KMH - target) < 1e-9

print()
print("## Tuning forks (speeds made up)")
for name, g in BANDS[:2]:
    f = g * 1e9
    print(f"{name} band: 35 mph fork = {shift(35 * MPH, f):,.0f} Hz, 65 mph fork = {shift(65 * MPH, f):,.0f} Hz")
fx, fk = shift(35 * MPH, 10.525e9), shift(MPH, f0)
print(f"X band 35 mph fork in front of a K band gun reads {fx / fk:.1f} mph")
print("A 440 Hz fork reads", f"{440 / per_kmh:.1f} km/h on K band")
