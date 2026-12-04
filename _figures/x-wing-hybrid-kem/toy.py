"""The toy hybrid of the X-Wing post, and the full-size checks that need no library.

Run: python3 _figures/x-wing-hybrid-kem/toy.py > _figures/x-wing-hybrid-kem/toy.out.md

Toy sizes: Diffie-Hellman modulo 23 in place of X25519, the 3-number scheme of the Kyber post
in place of ML-KEM-768, and one byte per value in place of 32. The hash is the real SHA3-256.
"""
from hashlib import sha3_256

LABEL = rb"\.//^" + b"\\"           # the X-Wing label, 6 bytes
assert LABEL.hex() == "5c2e2f2f5e5c"

# ---- half 1: Diffie-Hellman modulo 23 (stands in for X25519) ----
P, G = 23, 2                        # 2 has order 11 modulo 23


def dh(k, u):
    return pow(u, k, P)


# ---- half 2: the toy of the Kyber post, with the hash steps of ML-KEM added ----
Q = 97
A = [[31, 58, 12], [76, 5, 90], [44, 63, 27]]
S = [1, -1, 1]
E = [1, 0, -1]
Z = 0x5A                            # the secret byte used for rejected ciphertexts, made up


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


B = [(dot(row, S) + e) % Q for row, e in zip(A, E)]
assert B == [83, 64, 7]             # the public key of the Kyber post


def g_hash(m):
    """ML-KEM derives the key K and Bob's small values from m and the public key. Here: 8 bytes of SHA3-256."""
    d = sha3_256(bytes([m] + B)).digest()
    small = [x % 3 - 1 for x in d[1:8]]
    return d[0], small[0:3], small[3:6], small[6], d[:8]


def encrypt(m, r, e1, e2):
    u = [(sum(A[i][j] * r[i] for i in range(3)) + e1[j]) % Q for j in range(3)]
    v = (dot(B, r) + e2 + (Q // 2) * m) % Q
    return u, v


def decrypt(u, v):
    w = (v - dot(S, u)) % Q
    return (1 if Q // 4 < w <= 3 * Q // 4 else 0), w


def encaps_m(m):
    k, r, e1, e2, _ = g_hash(m)
    return k, encrypt(m, r, e1, e2)


def decaps_m(ct):
    """Decrypt, encrypt again, compare. A ciphertext that does not come back gets a key made from Z."""
    u, v = ct
    m, _ = decrypt(u, v)
    k, r, e1, e2, _ = g_hash(m)
    if encrypt(m, r, e1, e2) == (u, v):
        return k
    return sha3_256(bytes([Z] + u + [v])).digest()[0]


def combiner(ss_m, ss_x, ct_x, pk_x):
    return sha3_256(bytes([ss_m, ss_x, ct_x, pk_x]) + LABEL).digest()


def naive(ss_m, ss_x):
    return sha3_256(bytes([ss_m, ss_x])).digest()


def toy():
    print("## The toy\n")
    sk_x, ek_x = 6, 9
    pk_x = dh(sk_x, G)
    ct_x, ss_x = dh(ek_x, G), dh(ek_x, pk_x)
    print(f"DH half: pk_X = 2^{sk_x} mod 23 = {2 ** sk_x} mod 23 = {pk_x}")
    print(f"ct_X = 2^{ek_x} mod 23 = {2 ** ek_x} mod 23 = {ct_x}")
    print(f"ss_X = {pk_x}^{ek_x} mod 23 = {ss_x}; Alice: {ct_x}^{sk_x} mod 23 = {ct_x ** sk_x} mod 23 = {dh(sk_x, ct_x)}")
    assert dh(sk_x, ct_x) == ss_x

    m = 1
    k, r, e1, e2, d = g_hash(m)
    print(f"\nML-KEM half: SHA3-256(01 53 40 07) starts {d.hex(' ')}")
    print(f"K = 0x{k:02x} = {k}; bytes mod 3 minus 1: r = {r}, e1 = {e1}, e2 = {e2}")
    u, v = encrypt(m, r, e1, e2)
    atr = [sum(A[i][j] * r[i] for i in range(3)) for j in range(3)]
    print(f"A^T r = {atr}; u = {u}; b.r = {dot(B, r)}; v = {dot(B, r)} + {e2} + 48 = {dot(B, r) + e2 + 48} mod 97 = {v}")
    mm, w = decrypt(u, v)
    print(f"Alice: s.u = {dot(S, u)}, w = {v} - ({dot(S, u)}) = {v - dot(S, u)} mod 97 = {w}, bit {mm}")
    assert mm == m and decaps_m((u, v)) == k
    ss_m, ct_m = k, (u, v)

    ss = combiner(ss_m, ss_x, ct_x, pk_x)
    msg = bytes([ss_m, ss_x, ct_x, pk_x]) + LABEL
    print(f"\ncombiner input ({len(msg)} bytes): {msg.hex(' ')}")
    print(f"ss = SHA3-256(...) = {ss.hex()}")
    assert combiner(decaps_m(ct_m), dh(sk_x, ct_x), ct_x, pk_x) == ss

    print("\n| | Public key | Ciphertext | Secret |\n|---|---|---|---|")
    print(f"| Diffie-Hellman half | {pk_x} | {ct_x} | {ss_x} |")
    print(f"| ML-KEM half | {tuple(B)} | {tuple(u)}, {v} | {ss_m} |")
    print(f"| Together | {tuple(B)}, {pk_x} | {tuple(u)}, {v}, {ct_x} | {ss.hex()[:8]}... |")

    print("\n### Tamper 1: another ct_X\n")
    ct_x2 = P - ct_x
    print(f"ct_X' = 23 - {ct_x} = {ct_x2}; {ct_x2}^{sk_x} mod 23 = {dh(sk_x, ct_x2)} (same as {ss_x})")
    assert dh(sk_x, ct_x2) == ss_x and ct_x2 != ct_x
    same = [c for c in range(1, P) if dh(sk_x, c) == ss_x]
    print(f"all ct_X that give ss_X = {ss_x} under sk_X = {sk_x}: {same}")
    print(f"naive  H(ss_M, ss_X):        {naive(ss_m, ss_x).hex()[:8]}... for both")
    print(f"X-Wing with ct_X = {ct_x}:  {ss.hex()[:8]}...")
    print(f"X-Wing with ct_X = {ct_x2}: {combiner(ss_m, ss_x, ct_x2, pk_x).hex()[:8]}...")
    assert combiner(ss_m, ss_x, ct_x2, pk_x) != ss

    print("\n### Tamper 2: another ct_M\n")
    v2 = (v + 1) % Q
    m2, w2 = decrypt(u, v2)
    k2 = decaps_m((u, v2))
    print(f"v' = {v2}: w = {w2}, still bit {m2}. Re-encrypting bit {m2} gives v = {v}, not {v2}: rejected.")
    print(f"rejected key = first byte of SHA3-256({bytes([Z] + u + [v2]).hex(' ')}) = 0x{k2:02x} = {k2} (the honest K is {k})")
    assert m2 == m and k2 != k
    print(f"bare encryption (no re-encryption check) would return bit {m2} again")
    # every ciphertext that differs from the honest one in one number
    others = [(u[:i] + [x] + u[i + 1:], v) for i in range(3) for x in range(Q) if x != u[i]]
    others += [(u, x) for x in range(Q) if x != v]
    same_bit = sum(decrypt(*c)[0] == m for c in others)
    same_key = sum(decaps_m(c) == k for c in others)
    print(f"{len(others)} ciphertexts differ from the honest one in one number: {same_bit} decrypt to the same bit, "
          f"{same_key} decapsulate to the same K (a one-byte key repeats by chance once in 256)")
    print(f"X-Wing with v' = {v2}: {combiner(k2, ss_x, ct_x, pk_x).hex()[:8]}...")


# ---- full size, no library: X25519 from RFC 7748 ----
P25519, A24 = 2 ** 255 - 19, 121665


def x25519(k, u):
    k = bytearray(k)
    k[0] &= 248
    k[31] &= 127
    k[31] |= 64
    k = int.from_bytes(k, "little")
    x1 = int.from_bytes(u, "little") & (2 ** 255 - 1)     # the top bit of the last byte is masked
    x2, z2, x3, z3, swap = 1, 0, x1, 1, 0
    for t in reversed(range(255)):
        bit = (k >> t) & 1
        if swap ^ bit:
            x2, x3, z2, z3 = x3, x2, z3, z2
        swap = bit
        a, b, c, d = (x2 + z2) % P25519, (x2 - z2) % P25519, (x3 + z3) % P25519, (x3 - z3) % P25519
        aa, bb, da, cb = a * a % P25519, b * b % P25519, d * a % P25519, c * b % P25519
        e = (aa - bb) % P25519
        x3, z3 = (da + cb) ** 2 % P25519, x1 * (da - cb) ** 2 % P25519
        x2, z2 = aa * bb % P25519, e * (aa + A24 * e) % P25519
    if swap:
        x2, z2 = x3, z3
    return (x2 * pow(z2, P25519 - 2, P25519) % P25519).to_bytes(32, "little")


BASE = (9).to_bytes(32, "little")


def blocks(n, rate=136):
    """SHA3-256 absorbs 136 bytes per call of Keccak, and padding needs at least one byte."""
    return n // rate + 1


def full_size():
    print("\n## Full size\n")
    # RFC 7748 section 5.2, first test vector
    k = bytes.fromhex("a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4")
    u = bytes.fromhex("e6db6867583030db3594c1a424b15f7c726624ec26b3353b10a903a6d0ab1c4c")
    out = x25519(k, u)
    assert out.hex() == "c3da55379de9c6908e94ea4df28d084f32eccf03491c71f754b4075577a28552"
    print("X25519 matches the first test vector of RFC 7748 section 5.2")
    u2 = u[:31] + bytes([u[31] | 0x80])
    assert u2 != u and x25519(k, u2) == out
    print(f"last byte of u: {u[31]:02x} -> {u2[31]:02x} (top bit set): same X25519 output, {out.hex()[:16]}...")
    # RFC 7748 section 6.1
    a = bytes.fromhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
    b = bytes.fromhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
    assert x25519(a, x25519(b, BASE)) == x25519(b, x25519(a, BASE))
    assert x25519(a, x25519(b, BASE)).hex() == "4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"

    n = 4 * 32 + len(LABEL)
    assert sha3_256().block_size == 136
    print(f"\ncombiner input: 4 x 32 + {len(LABEL)} = {n} bytes -> {blocks(n)} block; with ct_M: {n} + 1088 = {n + 1088} bytes -> {blocks(n + 1088)} blocks")
    print(f"public key 1184 + 32 = {1184 + 32}; ciphertext 1088 + 32 = {1088 + 32}; seed 32 -> SHAKE256 -> 96 = 32 (d) + 32 (z) + 32 (sk_X)")
    print(f"ML-KEM-768 decapsulation key {2400} bytes; the first paper's X-Wing private key 2400 + 32 + 32 = {2400 + 64}")
    print(f"paper, cycles: SHA3-256 {12586} / {1774} = {12586 / 1774:.2f}; encaps {150708} / {139374} = {150708 / 139374:.3f} "
          f"({150708 - 139374} cycles); decaps {128336} / {116930} = {128336 / 116930:.3f} ({128336 - 116930} cycles); "
          f"hash difference {12586 - 1774}")
    print(f"HPKE code point: 25519 + 203 = {25519 + 203} = 0x{25519 + 203:04x}")


if __name__ == "__main__":
    toy()
    full_size()
