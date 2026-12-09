"""The by-hand example of the galactic attack post, and the arithmetic behind its numbers.

Run: python3 _figures/ml-kem-galactic-attack/toy.py > _figures/ml-kem-galactic-attack/toy.out.md

Part 1 is Ring-LWE over R = Z[x]/(x^2 + 1) modulo 13: the ring of the paper at degree n = 2,
with one secret polynomial and one sample. It builds the q-ary lattice, the embedding lattice
of the paper's Definition 11.9 with the factor of Proposition 11.11, and finds the dense
rank-one piece by listing short vectors.

Part 2 is the problem of the paper's Theorem 1.1 at rank 2: a rotation of Z^2 given by a Gram matrix.

Part 3 recomputes every exponent quoted in the post from the formulas printed in the paper.
"""
import itertools
import math
from fractions import Fraction

# ---------------------------------------------------------------- part 1: the ring and the lattice
N, Q = 2, 13
A = (2, 4)            # public:  a = 2 + 4x
S = (1, 1)            # secret:  s = 1 + x
E = (0, -1)           # error:   e = -x


def mul(a, b):
    """(a0 + a1 x)(b0 + b1 x) with x^2 = -1."""
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def neg(a):
    return (-a[0], -a[1])


def mod(a, q=Q):
    return (a[0] % q, a[1] % q)


def centred(v, q=Q):
    """Representative of v modulo q with the smallest absolute value."""
    v %= q
    return v - q if v > q // 2 else v


def poly(a):
    """(2, 4) -> '2 + 4x'."""
    c0, c1 = a
    if c1 == 0:
        return str(c0)
    x = "x" if abs(c1) == 1 else f"{abs(c1)}x"
    if c0 == 0:
        return x if c1 > 0 else "-" + x
    return f"{c0} {'+' if c1 > 0 else '-'} {x}"


def norm2(v):
    return sum(c * c for c in v)


X = (0, 1)
AS = mul(A, S)
B = mod(add(AS, E))


def lattice_vectors(a, bound, shift=(0, 0)):
    """All (y, y') in Z^4 with y' = a*y + shift (mod 13) and squared length at most bound."""
    out = []
    r = math.isqrt(bound)
    rng = range(-r, r + 1)
    for y in itertools.product(rng, rng):
        if norm2(y) > bound:
            continue
        p = add(mul(a, y), shift)
        for y2 in itertools.product(rng, rng):
            if (y2[0] - p[0]) % Q or (y2[1] - p[1]) % Q:
                continue
            if norm2(y) + norm2(y2) <= bound:
                out.append(y + y2)
    return out


def gram_det(vs):
    """Determinant of the Gram matrix of a list of integer vectors, exactly."""
    g = [[Fraction(sum(a * b for a, b in zip(u, v))) for v in vs] for u in vs]
    det = Fraction(1)
    for i in range(len(g)):
        piv = next((r for r in range(i, len(g)) if g[r][i] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != i:
            g[i], g[piv] = g[piv], g[i]
            det = -det
        det *= g[i][i]
        for r in range(i + 1, len(g)):
            f = g[r][i] / g[i][i]
            g[r] = [x - f * y for x, y in zip(g[r], g[i])]
    return det


def check_semistable():
    """The lattice of pairs (y, a*y mod 13) has covolume 13^2 in rank 4, so its normalised
    determinant is 13^(1/2). It is semistable when no sublattice is denser than that:
    rank 1 needs length^2 >= 13, rank 2 needs covolume^2 >= 13^2, rank 3 needs covolume^2 >= 13^3."""
    near = [v for v in lattice_vectors(A, 24) if any(v)]
    lam1 = min(norm2(v) for v in near)
    det2 = min(d for d in (gram_det(p) for p in itertools.combinations(near, 2)) if d > 0)
    # rank 3: a primitive sublattice of rank 3 is the kernel of a primitive dual vector y*, and its
    # covolume is 13^2 * |y*|. 13 times the dual lattice is the lattice of the pairs (w, w') with
    # w = -conj(a) * w' (mod 13).
    conj_a = (A[0], -A[1])
    dual = [v for v in lattice_vectors(neg(conj_a), 24) if any(v)]   # as pairs (w', w)
    lam1_dual = min(norm2(v) for v in dual)                          # |13 y*|^2
    det3 = Fraction(Q ** 4 * lam1_dual, Q ** 2)                      # (13^2)^2 * |y*|^2
    assert lam1 >= Q and det2 >= Q ** 2 and det3 >= Q ** 3
    return lam1, det2, det3, len([v for v in near if norm2(v) == lam1])


def embedding_vectors(bound_times_4):
    """Vectors (y, y', z) of the embedding lattice (Lambda x 0) + R (t, 1), t = (0, b), with
    squared length |y|^2 + |y'|^2 + (13/4)|z|^2 at most bound_times_4 / 4. Lengths are kept times 4."""
    out = []
    zr = math.isqrt(bound_times_4 // Q) + 1
    for z in itertools.product(range(-zr, zr + 1), repeat=2):
        rest = bound_times_4 - Q * norm2(z)
        if rest < 0:
            continue
        for v in lattice_vectors(A, rest // 4, shift=mul(z, B)):
            if any(v) or any(z):
                out.append((v + z, 4 * norm2(v) + Q * norm2(z)))
    return out


def part1():
    print("## Part 1: Ring-LWE over Z[x]/(x^2 + 1) modulo 13\n")
    print(f"a = {poly(A)}, s = {poly(S)}, e = {poly(E)}\n")
    print(f"a*s = {poly(AS)}, a*s + e = {poly(add(AS, E))}, b = {poly(B)} (mod 13)\n")
    assert AS == (-2, 6) and B == (11, 5)

    print("Multiplying by x turns (c0, c1) into (-c1, c0):\n")
    print("| polynomial | pair | times x | pair | length^2 |")
    print("|---|---|---|---|---:|")
    for name, p in (("s", S), ("e", E), ("a", A), ("b", B)):
        xp = mul(X, p)
        assert xp == (-p[1], p[0]) and norm2(xp) == norm2(p)
        print(f"| {name} = {poly(p)} | {p} | {poly(xp)} | {xp} | {norm2(p)} |")
    print()

    lam1, det2, det3, kissing = check_semistable()
    print(f"q-ary lattice: covolume 13^2 = {Q ** 2}, rank 4, normalised determinant 13^(1/2) = {math.sqrt(Q):.3f}\n")
    print(f"shortest nonzero vector: length^2 = {lam1} ({kissing} of them), "
          f"densest rank-2 sublattice: covolume^2 = {det2} (needs >= {Q ** 2}), "
          f"densest rank-3: covolume^2 = {det3} (needs >= {Q ** 3}). Semistable.\n")

    v = S + mod(mul(A, S))                      # the lattice point (s, a*s mod 13)
    t = (0, 0) + B                              # the target (0, b)
    diff = tuple(a - b for a, b in zip(t, v))
    assert diff == neg(S) + E
    print(f"lattice point (s, a*s mod 13) = {v}, target (0, b) = {t}, difference = {diff}, "
          f"length^2 = {norm2(diff)}, length = {math.sqrt(norm2(diff)):.3f}\n")
    w = math.sqrt(Q) / 2
    assert norm2(diff) < Q / 4
    print(f"embedding factor w = 13^(1/2)/2 = {w:.3f}, w^2 = {Q / 4}; the difference is shorter than w\n")

    # the embedding lattice: rank 6, covolume 13^2 * w^2
    covol = Q ** 2 * Q / 4
    nd = covol ** (1 / 6)
    print(f"embedding lattice: rank 6, covolume 13^2 * 13/4 = {covol}, normalised determinant = {nd:.3f}, "
          f"squared = {nd * nd:.3f}\n")
    short = sorted(embedding_vectors(int(4 * nd * nd)), key=lambda p: p[1])
    print(f"vectors of the embedding lattice with length at most {nd:.3f}:\n")
    print("| (y, y', z) | length^2 | length |")
    print("|---|---:|---:|")
    for vec, n4 in short:
        print(f"| {vec} | {n4 / 4} | {math.sqrt(n4) / 2:.3f} |")
    print()
    wvec = neg(S) + E + (1, 0)
    xw = mul(X, neg(S)) + mul(X, E) + mul(X, (1, 0))
    units = {wvec, xw, tuple(-c for c in wvec), tuple(-c for c in xw)}
    assert {p[0] for p in short} == units, "the four shortest vectors should be the unit multiples of w"
    assert all(n4 == 25 for _, n4 in short)
    dot = sum(a * b for a, b in zip(wvec[:4], xw[:4])) + (Q / 4) * sum(a * b for a, b in zip(wvec[4:], xw[4:]))
    assert dot == 0
    print(f"w = (-s, e, 1) = {wvec}, x*w = {xw}, inner product = {dot}, both of length 2.5\n")
    print(f"the piece R*w is a square grid of spacing 2.5; the lattice around it has normalised determinant {nd:.3f}\n")
    s_found = neg(wvec[:2])
    assert s_found == S
    print(f"reading the secret from the vector whose last pair is (1, 0): s = {poly(s_found)}\n")

    # brute force for comparison: every secret and error with coefficients in {-1, 0, 1}
    sols = [(s, e) for s in itertools.product((-1, 0, 1), repeat=2) for e in itertools.product((-1, 0, 1), repeat=2)
            if mod(add(mul(A, s), e)) == B]
    assert sols == [(S, E)]
    print(f"brute force over the 81 pairs (s, e) with coefficients in -1, 0, 1: {len(sols)} solution\n")


# ---------------------------------------------------------------- part 2: a rotation of Z^2
def part2():
    print("## Part 2: a rotation of Z^2\n")
    b1, b2 = (2, 1), (1, 1)
    g = [[sum(a * b for a, b in zip(u, v)) for v in (b1, b2)] for u in (b1, b2)]
    assert g == [[5, 3], [3, 2]] and g[0][0] * g[1][1] - g[0][1] * g[1][0] == 1
    print(f"Gram matrix {g}, determinant 1\n")
    units = [(x, y) for x in range(-5, 6) for y in range(-5, 6)
             if g[0][0] * x * x + 2 * g[0][1] * x * y + g[1][1] * y * y == 1]
    print(f"integer (x, y) with 5x^2 + 6xy + 2y^2 = 1: {units}\n")
    assert sorted(units) == sorted([(1, -1), (-1, 1), (1, -2), (-1, 2)])
    u1, u2 = (1, -1), (1, -2)
    cross = g[0][0] * u1[0] * u2[0] + g[0][1] * (u1[0] * u2[1] + u1[1] * u2[0]) + g[1][1] * u1[1] * u2[1]
    assert cross == 0
    print(f"u1 = b1 - b2, u2 = b1 - 2 b2, inner product {cross}: an orthonormal basis\n")


# ---------------------------------------------------------------- part 3: the exponents
def part3():
    print("## Part 3: exponents (all are log2 of a count)\n")
    lg = math.log2

    # growth-rate table: n^3, n^(log2 n), 2^(n/8)
    print("| n | n^3 | n^(log2 n) | 2^(n/8) |")
    print("|---:|---:|---:|---:|")
    for e in (8, 10, 12, 16, 20):
        n = 2 ** e
        print(f"| {n:,} | 2^{3 * e} | 2^{e * e} | 2^{n // 8:,} |")
    print()

    # rotations of Z^m: T(m) = m^(4 log m + 4 log log 4m), against 2^(0.146 m) and 2^(0.1235 m)
    print("| m | 4 log^2 m | T exponent with the log log term | 0.146 m | 0.1235 m |")
    print("|---:|---:|---:|---:|---:|")
    for m in (256, 1024, 4096, 8192, 16384):
        t_lead = 4 * lg(m) ** 2
        t_full = lg(m) * (4 * lg(m) + 4 * lg(lg(4 * m)))
        print(f"| {m:,} | {t_lead:.0f} | {t_full:.0f} | {0.146 * m:.0f} | {0.1235 * m:.0f} |")
    print()
    m = 1024
    assert round(lg(m) * (4 * lg(m) + 4 * lg(lg(4 * m)))) == 543     # the paper's 2^543 at m = 1024
    for rate in (0.146, 0.1235):
        first = next(mm for mm in range(1024, 20000) if lg(mm) * (4 * lg(mm) + 4 * lg(lg(4 * mm))) < rate * mm)
        print(f"the T exponent drops below {rate} m at m = {first:,}\n")

    # the copies of the class state at rank 1,024, from the parameters of the paper's Table 5.1
    m = 1024
    r, big_r = m + 1, 145 * m * m
    lam = math.ceil(lg(4 * r * big_r))
    d = 16 * lam * lam
    kappa = next(kk for kk in range(1, 200) if 2 ** kk >= 2 * d * big_r)
    w = r * r + 1
    mu = r * r + math.ceil(lg(16 * kappa * (r + 1)))
    copies = lg(2 * mu) + (kappa - 2) * lg(w)
    print(f"rank 1,024: lambda = {lam}, d = {d:,}, kappa = {kappa}, copies N = 2 mu w^(kappa - 2) = 2^{copies:.1f}\n")
    assert (lam, d, kappa) == (40, 25600, 43) and round(copies) == 841

    # ML-KEM-512 in the paper's reduction: rank d + m + 1 = 5, sampling rank > n^(52 k^2)
    n, k = 256, 5
    rank_exp = 52 * k * k * lg(n)
    print(f"ML-KEM-512: n = {n}, module rank k = {k}: sampling rank > n^(52*{k * k}) = 256^{52 * k * k:,} = 2^{rank_exp:,.0f}\n")
    assert rank_exp == 10400
    print(f"decimal digits of 2^{rank_exp:.0f}: {math.floor(rank_exp * math.log10(2)) + 1:,}\n")
    print(f"entries of a Gram matrix of that rank: 2^{2 * rank_exp:,.0f}\n")
    t_exp = rank_exp * (4 * rank_exp + 4 * lg(rank_exp + 2))
    print(f"sampler bound D^(4 log D + 4 log log 4D) at D = 2^{rank_exp:.0f}: 2^{t_exp:,.0f}; "
          f"the 4 log^2 D part alone: 2^{4 * rank_exp ** 2:,.0f}; log^2 D: {rank_exp ** 2:,.0f}\n")
    print("| set | lattice rank 2k + 1 | log2 of the sampler's rank | log2 of the bound for one sample | known quantum attack |")
    print("|---|---:|---:|---:|---:|")
    for name, r, known in (("ML-KEM-512", 5, 107), ("ML-KEM-768", 7, 166), ("ML-KEM-1024", 9, 232)):
        ld = 52 * r * r * 8
        print(f"| {name} | {r} | {ld:,} | {ld * (4 * ld + 4 * lg(ld + 2)):,.0f} | {known} |")
    print()
    print(f"4 log2(10,402) = {4 * lg(10402):.1f}; 41,600 + that = {41600 + 4 * lg(10402):,.1f}\n")
    print(f"ratios 1024 to 512: known {232 / 107:.2f}, rank exponent {33696 / 10400:.2f}\n")

    # Lloyd: 10^120 operations; atoms: 10^80
    print(f"10^120 = 2^{120 * lg(10):.1f}; 10^90 = 2^{90 * lg(10):.1f}; 10^80 = 2^{80 * lg(10):.1f}\n")

    # Theorem 9.1's exponent (k^2 log n + k^4)^2 with every constant set to 1, at n = 256
    print("| set | paper's k = d + m | (k^2 * 8 + k^4)^2 | k * n |")
    print("|---|---:|---:|---:|")
    for name, kk in (("ML-KEM-512", 4), ("ML-KEM-768", 6), ("ML-KEM-1024", 8)):
        print(f"| {name} | {kk} | {(kk * kk * 8 + kk ** 4) ** 2:,} | {kk * 256:,} |")
    print()
    print(f"256^(1/7) = {256 ** (1 / 7):.2f}\n")

    # hypotheses of the two clean statements at n = 256
    print("| set | d | bound | sigma^2 | B^4 | n must exceed | q >= 18 d sigma^2 n | q >= 11 d B_inf^2 n |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, d, eta in (("ML-KEM-512", 2, 3), ("ML-KEM-768", 3, 2), ("ML-KEM-1024", 4, 2)):
        sigma2 = eta / 2                       # variance of a centred binomial with parameter eta
        b4 = eta ** 4 / sigma2 ** 2            # (eta / sigma)^4
        kk = 2 * d
        n_min = 10 * b4 * math.log(13 * 1.5 ** kk * math.log(2 * 3329))
        print(f"| {name} | {d} | {eta} | {sigma2} | {b4:.0f} | {n_min:,.0f} | {18 * d * sigma2 * 256:,.0f} | {11 * d * eta * eta * 256:,} |")
    print()
    print(f"4*10^4 (ln 256 + 2)^4 = {4e4 * (math.log(256) + 2) ** 4:,.0f}\n")
    t0 = 10 * (math.log(256) + 2)
    print(f"10 (ln 256 + 2) = {t0:.2f}; its fourth power = {t0 ** 4:,.0f}\n")
    for name, d in (("ML-KEM-512", 2), ("ML-KEM-768", 3), ("ML-KEM-1024", 4)):
        need = (2 * t0 ** (2 * d)) ** (2 / d)   # q^(d/2) >= 2 t0^(2d)
        print(f"{name}: q^(d/2) >= 2 (10 (ln n + 2))^(2d) needs q >= {need:,.0f}; that is {need / 3329:,.0f} times 3329\n")
    print(f"13 * 256 = {13 * 256}, and q = 3329 = 13 * 256 + 1\n")
    # the embedding condition at real size: error length against half of q^(1/2)
    for name, d, eta in (("ML-KEM-512", 2, 3), ("ML-KEM-768", 3, 2), ("ML-KEM-1024", 4, 2)):
        length = math.sqrt(eta / 2 * 2 * d * 256)
        print(f"{name}: typical length of (s, e) = {length:.2f}, q^(1/2) = {math.sqrt(3329):.2f}, ratio {length / math.sqrt(3329):.3f}")
    print()

    # the machine-checked family statement starts at n = 2^29
    e0 = 29
    n0 = 2 ** e0
    q0 = 13 * n0
    bits = math.ceil(lg(q0))
    print(f"n = 2^{e0} = {n0:,}: {n0 // 256:,} times 256; q >= 13 n = {q0:,}, {bits} bits per coefficient\n")
    print(f"public vector of 2 polynomials: 2 * {n0:,} * {bits} bits = {2 * n0 * bits / 8 / 1e9:.2f} GB "
          f"(ML-KEM-512: 2 * 256 * 12 bits = {2 * 256 * 12 // 8} bytes)\n")
    print(f"time bound there: 2^(c * {e0}^2) = 2^({e0 * e0} c); known attacks scaled with n: 2^{107 * n0 // 256:,}\n")

    # where the sampler bound for the ML-KEM-512 family meets a known attack that scales with n
    def sampler(e):                            # log2 of D^(4 log D + 4 log log 4D) at D = n^1300, n = 2^e
        ld = 1300 * e
        return ld * (4 * ld + 4 * lg(ld + 2))

    print("| log2 n | sampler bound at rank n^1300 | 107 n / 256 |")
    print("|---:|---:|---:|")
    for e in (8, 16, 24, 29, 32, 34, 35, 36):
        print(f"| {e} | {sampler(e):,.0f} | {107 * 2 ** (e - 8):,} |")
    print()
    cross = next(e / 100 for e in range(800, 4000) if 107 * 2 ** (e / 100 - 8) >= sampler(e / 100))
    print(f"the two meet at log2 n = {cross:.1f}, n = {2 ** cross:,.0f}\n")


if __name__ == "__main__":
    part1()
    part2()
    part3()
