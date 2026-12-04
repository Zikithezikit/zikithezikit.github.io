"""Figures for the x-wing-hybrid-kem post. Run: python3 _figures/x-wing-hybrid-kem/make_figures.py

The chart reads sha3.csv, which check_pykyber.py writes.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import blogstyle as bs  # noqa: E402
from sketch import Sketch  # noqa: E402

OUT = ROOT / "assets" / "images" / "x-wing-hybrid-kem"


def round_trip():
    s = Sketch()
    s.text(0, 0, 900, 34, "One X-Wing round trip", size=22, bold=True)
    s.text(0, 34, 900, 26, "sizes from the draft: only two messages cross the wire", size=14, color="muted")
    a = s.box(30, 84, 230, 250, "<b>Alice</b><br><small>keeps a 32-byte seed<br>and rebuilds both<br>secret keys from it</small>", "main", size=17)
    b = s.box(640, 84, 230, 250, "<b>Bob</b><br><small>picks a fresh X25519<br>key and lets ML-KEM<br>pick its random m</small>", "neutral", size=17)
    s.arrow(a, b, at=0.3)
    s.arrow(b, a, side="left", at=0.72, color="#5A9B4A")
    s.text(260, 104, 380, 50, "<b>public key</b>, 1,216 bytes<br>pk_M (1,184) then pk_X (32)", size=15)
    s.text(260, 210, 380, 50, "<b>ciphertext</b>, 1,120 bytes<br>ct_M (1,088) then ct_X (32)", size=15, color="green")
    both = s.box(200, 380, 500, 70, "<b>both compute the same 32 bytes</b><br><small>SHA3-256(ss_M, ss_X, ct_X, pk_X, label)</small>", "data", size=16)
    s.elbow(a, both, exit=(0.5, 1), entry=(0, 0.5))
    s.elbow(b, both, exit=(0.5, 1), entry=(1, 0.5))
    s.save(HERE / "round-trip.drawio", OUT / "round-trip.png",
           alt="Alice sends Bob a 1,216-byte public key made of the ML-KEM-768 key and the X25519 key. Bob answers with a 1,120-byte ciphertext made of the ML-KEM-768 ciphertext and his X25519 key. Both then hash the two secrets, Bob's X25519 key, Alice's X25519 key and a label into 32 bytes",
           caption="The two messages of X-Wing. Sizes are from section 5.1 of the draft.")


def combiner():
    s = Sketch()
    s.text(0, 0, 900, 34, "What the combiner hashes", size=22, bold=True)
    s.text(0, 34, 900, 26, "134 bytes, which fit in one SHA3-256 block of 136", size=14, color="muted")
    s.text(70, 76, 170, 26, "from ML-KEM-768", size=14, color="blue")
    s.text(240, 76, 510, 26, "from X25519", size=14, color="amber")
    x = 70
    for name, w, role in (("ss_M", 170, "main"), ("ss_X", 170, "amber"), ("ct_X", 170, "amber"), ("pk_X", 170, "amber")):
        s.box(x, 106, w, 64, f"<b>{name}</b><br><small>32 bytes</small>", role)
        x += w
    s.box(x, 106, 90, 64, "<b>label</b><br><small>6 bytes</small>", "neutral")
    s.line(450, 172, 450, 226, head="block")
    s.box(350, 228, 200, 56, "<b>SHA3-256</b>", "neutral")
    s.line(450, 286, 450, 340, head="block")
    s.box(350, 342, 200, 56, "<b>ss</b><br><small>32 bytes</small>", "data")
    s.box(620, 228, 250, 56, "<b>ct_M</b><br><small>1,088 bytes, not hashed</small>", "fail", dashed=True)
    s.save(HERE / "combiner.drawio", OUT / "combiner.png",
           alt="Five fields in a row: the ML-KEM secret, the X25519 secret, Bob's X25519 key, Alice's X25519 key, each 32 bytes, and a 6-byte label. They go into SHA3-256, which gives the 32-byte shared secret. The 1,088-byte ML-KEM ciphertext stands apart and is not hashed",
           caption="The combiner of section 5.3 of the draft. The widths are not to scale.")


def naive_attack():
    s = Sketch()
    s.text(0, 0, 900, 34, "Hashing only the two secrets", size=22, bold=True)
    s.text(0, 34, 900, 26, "the toy of section 06: ct_X = 6 and ct_X = 17 both give ss_X = 12", size=14, color="muted")
    m = s.box(30, 84, 220, 250, "<b>Mallory</b><br><small>recorded the ciphertext<br>(ct_M, 6) and wants<br>its secret</small>", "fail", size=17)
    a = s.box(650, 84, 220, 250, "<b>Alice</b><br><small>decapsulates what<br>she is sent, and uses<br>the result</small>", "main", size=17)
    s.arrow(m, a, at=0.3, color="#B8473D")
    s.arrow(a, m, side="left", at=0.72)
    s.text(250, 104, 400, 50, "<b>1.</b> a ciphertext Alice has not seen<br>(ct_M, 17)", size=15, color="red")
    s.text(250, 210, 400, 50, "<b>2.</b> something keyed with its secret<br>H(42, 12) = 9ec4aa15...", size=15)
    out = s.box(200, 380, 500, 70, "<b>the recorded secret is also H(42, 12)</b><br><small>the hash never saw ct_X</small>", "fail", size=16)
    s.elbow(m, out, exit=(0.5, 1), entry=(0, 0.5), color="#B8473D")
    s.save(HERE / "naive-attack.drawio", OUT / "naive-attack.png",
           alt="Mallory recorded a ciphertext whose X25519 part is 6. She sends Alice the same ciphertext with 17 in its place. Alice derives the hash of 42 and 12 for it, which is also the secret of the recorded ciphertext, because the hash did not include the X25519 part",
           caption="The attack on a combiner that hashes only the two secrets, with the toy's numbers.")


def seed():
    s = Sketch()
    s.text(0, 0, 900, 34, "From a 32-byte seed to the key pair", size=22, bold=True)
    s.text(0, 34, 900, 26, "this runs at key generation and again at every decapsulation", size=14, color="muted")
    s.box(350, 78, 200, 52, "<b>sk</b><br><small>32 random bytes</small>", "neutral")
    s.line(450, 132, 450, 164, head="block")
    s.box(350, 166, 200, 52, "<b>SHAKE256</b><br><small>96 bytes out</small>", "neutral")
    s.line(450, 220, 450, 252, head="block")
    for x, name, role in ((180, "d", "main"), (360, "z", "main"), (540, "sk_X", "amber")):
        s.box(x, 254, 180, 56, f"<b>{name}</b><br><small>32 bytes</small>", role)
    s.line(360, 312, 360, 354, head="block")
    s.line(630, 312, 630, 354, head="block")
    s.box(180, 356, 360, 64, "<b>ML-KEM-768.KeyGen_internal(d, z)</b><br><small>pk_M 1,184 bytes, sk_M 2,400 bytes</small>", "main")
    s.box(540, 356, 180, 64, "<b>X25519(sk_X, 9)</b><br><small>pk_X 32 bytes</small>", "amber")
    s.line(360, 422, 360, 454, head="block")
    s.line(630, 422, 630, 454, head="block")
    s.box(180, 456, 540, 52, "<b>public key</b> = pk_M then pk_X, 1,216 bytes", "data")
    s.save(HERE / "seed.drawio", OUT / "seed.png",
           alt="A 32-byte seed goes through SHAKE256 and comes out as 96 bytes: d, z and the X25519 secret key, 32 bytes each. d and z give the ML-KEM-768 key pair, and the X25519 secret key gives the X25519 public key. The two public keys together are the 1,216-byte X-Wing public key",
           caption="Key expansion, from section 5.2 of the draft.")


def sha3_chart():
    import matplotlib.pyplot as plt

    rows = [(int(r["bytes"]), float(r["seconds"]) * 1e9) for r in csv.DictReader((HERE / "sha3.csv").open())]
    t = dict(rows)
    bs.apply()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for edge in range(136, 1401, 136):
        ax.axvline(edge, color=bs.COLORS["grid"], lw=1)
    ax.plot(*zip(*rows), color=bs.COLORS["blue"], lw=0, marker="o", ms=3.5)
    for n, dx, dy in ((134, 60, -480), (1222, -330, 330)):
        ax.annotate(f"{n:,} bytes: {t[n]:,.0f} ns", (n, t[n]), (n + dx, t[n] + dy), color=bs.COLORS["ink"],
                    arrowprops={"arrowstyle": "-", "color": bs.COLORS["faint"]})
        ax.plot([n], [t[n]], marker="o", ms=7, color=bs.COLORS["red"])
    ax.set_xlabel("input length (bytes)")
    ax.set_ylabel("time per hash (ns)")
    ax.set_xlim(0, 1400)
    ax.set_ylim(0, max(t.values()) * 1.2)
    ax.grid(axis="x", visible=False)
    bs.titles(fig, "SHA3-256 costs one step per 136 bytes",
              "hashlib on one core. The vertical lines are multiples of 136, the block size.")
    bs.save_png(fig, OUT / "sha3-steps.png",
                alt=f"Time of one SHA3-256 call against input length. The time is flat inside each 136-byte block and steps up at every multiple of 136. 134 bytes take {t[134]:,.0f} nanoseconds and 1,222 bytes take {t[1222]:,.0f}",
                caption="Measured with Python's hashlib on an Intel Core i7-7700, best of 7 rounds of 20,000 calls. The time at 0 bytes is the cost of the call itself.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    round_trip()
    combiner()
    naive_attack()
    seed()
    sha3_chart()
