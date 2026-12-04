"""Full-size checks and measurements for the X-Wing post, with pykyber.

Run in a venv that has pykyber 3.0.0:
    python _figures/x-wing-hybrid-kem/check_pykyber.py .sources/x-wing-hybrid-kem/draft/xwing-11.txt \
        > _figures/x-wing-hybrid-kem/check.out.md

The argument is the text of draft-connolly-cfrg-xwing-kem-11. The test vectors are read from its appendix C.
Writes sha3.csv (time of SHA3-256 by input length) next to this file, for the chart.
"""
import re
import statistics
import sys
import timeit
from hashlib import sha3_256, shake_256
from pathlib import Path

import pykyber

from toy import BASE, LABEL, x25519

HERE = Path(__file__).resolve().parent
XW, MK = pykyber.ML_KEM_768_X25519, pykyber.ML_KEM_768


def vectors(text):
    """The (seed, pk, ct, ss) test vectors of appendix C."""
    start = text.index("Appendix C.  Test vectors", text.index("Authors' Addresses"))    # skip the table of contents
    body = text[start:text.index("Appendix D.  Example", start)]
    body = "\n".join(l for l in body.split("\n") if "Connolly, et al." not in l and "Internet-Draft" not in l)
    fields = re.findall(r"^(seed|sk|pk|eseed|ct|ss)\b((?:\s+[0-9a-f]{8,})+)", body, re.M)
    out, cur = [], {}
    for name, value in fields:
        if name == "seed" and cur:
            out.append(cur)
            cur = {}
        cur[name] = bytes.fromhex("".join(value.split()))
    return out + [cur]


def parts(seed, ct):
    """Rebuild the X-Wing secret from ML-KEM-768, X25519, SHAKE256 and SHA3-256 as separate pieces."""
    expanded = shake_256(seed).digest(96)
    mlkem = MK(seed=expanded[0:64])
    sk_x = expanded[64:96]
    pk_x = x25519(sk_x, BASE)
    ct_m, ct_x = ct[:1088], ct[1088:]
    ss_m = mlkem.decapsulate(ct_m)
    ss_x = x25519(sk_x, ct_x)
    return mlkem.public_key + pk_x, ss_m, ss_x, sha3_256(ss_m + ss_x + ct_x + pk_x + LABEL).digest()


def per_call(f, calls=500, rounds=7):
    return statistics.median(timeit.repeat(f, number=calls, repeat=rounds)) / calls


def main(draft):
    vs = vectors(Path(draft).read_text())
    print(f"pykyber {pykyber.__version__ if hasattr(pykyber, '__version__') else '3.0.0'}, {XW.SPEC}, {len(vs)} test vectors in the draft")
    for i, v in enumerate(vs, 1):
        assert (len(v["seed"]), len(v["pk"]), len(v["ct"]), len(v["ss"])) == (32, 1216, 1120, 32)
        kp = XW(seed=v["seed"])
        assert kp.public_key == v["pk"] and kp.secret_key == v["seed"]
        assert kp.decapsulate(v["ct"]) == v["ss"]
        pk, ss_m, ss_x, ss = parts(v["seed"], v["ct"])
        assert pk == v["pk"] and ss == v["ss"]
        print(f"vector {i}: seed {v['seed'].hex()[:16]}..., pykyber gives the draft's public key and shared secret {v['ss'].hex()[:16]}...; "
              f"so do the separate pieces")

    v = vs[0]
    kp = XW(seed=v["seed"])
    _, ss_m, ss_x, ss = parts(v["seed"], v["ct"])
    print(f"\nvector 1: ss_M {ss_m.hex()[:16]}..., ss_X {ss_x.hex()[:16]}..., ss {ss.hex()[:16]}...")

    # tamper with the X25519 part: set the top bit of the last byte
    ct2 = v["ct"][:-1] + bytes([v["ct"][-1] ^ 0x80])
    _, ss_m2, ss_x2, ss2 = parts(v["seed"], ct2)
    assert ss_m2 == ss_m and ss_x2 == ss_x and ss2 != ss and kp.decapsulate(ct2) == ss2
    print(f"last byte {v['ct'][-1]:02x} -> {ct2[-1]:02x}: ss_M same, ss_X same, X-Wing secret {ss2.hex()[:16]}... (was {ss.hex()[:16]}...)")

    # tamper with the ML-KEM part: flip one bit of the first byte
    ct3 = bytes([v["ct"][0] ^ 1]) + v["ct"][1:]
    _, ss_m3, ss_x3, ss3 = parts(v["seed"], ct3)
    assert ss_m3 != ss_m and ss_x3 == ss_x and ss3 != ss and kp.decapsulate(ct3) == ss3
    print(f"first byte {v['ct'][0]:02x} -> {ct3[0]:02x}: ss_M {ss_m3.hex()[:16]}... (was {ss_m.hex()[:16]}...), ss_X same, "
          f"X-Wing secret {ss3.hex()[:16]}...")

    # time per call
    print("\n| Class | Key generation | Encapsulation | Decapsulation |\n|---|---:|---:|---:|")
    for cls in (MK, XW):
        kp = cls()
        res = cls.encapsulate(kp.public_key)
        t = [per_call(cls), per_call(lambda: cls.encapsulate(kp.public_key)), per_call(lambda: kp.decapsulate(res.ciphertext))]
        print(f"| `{cls.__name__}` | " + " | ".join(f"{x * 1e6:.0f} µs" for x in t) + " |")

    # SHA3-256 by input length
    def sha(n, number=20000):
        data = bytes(n)
        return min(timeit.repeat(lambda: sha3_256(data).digest(), number=number, repeat=7)) / number

    rows = [(n, sha(n)) for n in range(0, 1401, 17)] + [(134, sha(134)), (1222, sha(1222))]
    (HERE / "sha3.csv").write_text("bytes,seconds\n" + "\n".join(f"{n},{t:.3e}" for n, t in sorted(rows)) + "\n")
    t134, t1222 = dict(rows)[134], dict(rows)[1222]
    print(f"\nSHA3-256 with hashlib: 134 bytes {t134 * 1e9:.0f} ns, 1,222 bytes {t1222 * 1e9:.0f} ns, ratio {t1222 / t134:.2f}, "
          f"difference {(t1222 - t134) * 1e6:.2f} µs")


if __name__ == "__main__":
    main(sys.argv[1])
