import itertools, math

q = 13
def mul(a, b):                                   # (a0 + a1 x)(b0 + b1 x) with x^2 = -1
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])

a, s, e = (2, 4), (1, 1), (0, -1)
b = tuple((u + v) % q for u, v in zip(mul(a, s), e))
print("b =", b)                                  # the public value 11 + 5x

small = range(-2, 3)
for y in itertools.product(small, repeat=2):     # search without using s or e
    for z in itertools.product(small, repeat=2):
        t = [u + v for u, v in zip(mul(a, y), mul(z, b))]
        y2 = tuple((c + 6) % q - 6 for c in t)   # the shortest y' with y' = a*y + z*b (mod 13)
        length2 = sum(c * c for c in y + y2) + 13 / 4 * sum(c * c for c in z)
        if 0 < length2 <= 8.19:                  # 8.19 is the typical spacing 2.86, squared
            print(y, y2, z, length2)
            if z == (1, 0):
                print("s =", (-y[0], -y[1]))

rank = 52 * 5 * 5 * math.log2(256)               # ML-KEM-512: log2 of 256^(52 * 25)
print(rank, 2 * rank, round(rank * (4 * rank + 4 * math.log2(rank + 2))))
