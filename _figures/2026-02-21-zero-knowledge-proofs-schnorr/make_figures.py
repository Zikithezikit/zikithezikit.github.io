"""Figures for the Schnorr post. Run: python3 _figures/2026-02-21-zero-knowledge-proofs-schnorr/make_figures.py"""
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


p, q, g, x, y = 23, 11, 2, 7, 13
k, c = 4, 5
t = pow(g, k, p)
s_ = (k + c * x) % q
assert (t, s_) == (16, 6) and pow(g, s_, p) == t * pow(y, c, p) % p == 18


def moves_diagram():
    """The three moves of section 06 with the toy numbers."""
    s = Sketch()
    s.text(0, 0, 900, 34, "The three moves, with the toy numbers", size=22, bold=True)
    s.text(0, 34, 900, 26, "p = 23, q = 11, g = 2. The secret is x = 7 and the public key is y = 13", size=14, color="muted")
    P = s.box(30, 84, 220, 240, "<b>Prover</b><br><small>knows x = 7<br>picks k = 4</small>", "main", size=17)
    V = s.box(650, 84, 220, 240, "<b>Verifier</b><br><small>knows y = 13<br>picks c = 5</small>", "neutral", size=17)
    s.arrow(P, V, at=0.25)
    s.arrow(V, P, side="left", at=0.5, color="#5A9B4A")
    s.arrow(P, V, at=0.75)
    s.text(250, 112, 400, 30, "<b>1. commit</b>  t = 2⁴ mod 23 = 16", size=15)
    s.text(250, 172, 400, 30, "<b>2. challenge</b>  c = 5", size=15, color="green")
    s.text(250, 232, 400, 30, "<b>3. respond</b>  s = (4 + 5 × 7) mod 11 = 6", size=15)
    chk = s.box(610, 364, 300, 64, "<b>check</b><br><small>2⁶ and 16 × 13⁵ are both 18 mod 23</small>", "data", size=15)
    s.elbow(V, chk)
    s.save(HERE / "three-moves.drawio", OUT / "three-moves.png",
           alt="The prover sends the commitment t = 16, the verifier answers with the challenge c = 5, and the prover sends the response s = 6. The verifier checks that 2 to the 6 and 16 times 13 to the 5 are both 18 modulo 23",
           caption="One run of the protocol in the toy group. Only t, c and s cross the wire.")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    moves_diagram()
