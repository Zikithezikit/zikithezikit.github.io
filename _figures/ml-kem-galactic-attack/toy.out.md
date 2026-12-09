## Part 1: Ring-LWE over Z[x]/(x^2 + 1) modulo 13

a = 2 + 4x, s = 1 + x, e = -x

a*s = -2 + 6x, a*s + e = -2 + 5x, b = 11 + 5x (mod 13)

Multiplying by x turns (c0, c1) into (-c1, c0):

| polynomial | pair | times x | pair | length^2 |
|---|---|---|---|---:|
| s = 1 + x | (1, 1) | -1 + x | (-1, 1) | 2 |
| e = -x | (0, -1) | 1 | (1, 0) | 1 |
| a = 2 + 4x | (2, 4) | -4 + 2x | (-4, 2) | 20 |
| b = 11 + 5x | (11, 5) | -5 + 11x | (-5, 11) | 146 |

q-ary lattice: covolume 13^2 = 169, rank 4, normalised determinant 13^(1/2) = 3.606

shortest nonzero vector: length^2 = 14 (4 of them), densest rank-2 sublattice: covolume^2 = 185 (needs >= 169), densest rank-3: covolume^2 = 2366 (needs >= 2197). Semistable.

lattice point (s, a*s mod 13) = (1, 1, 11, 6), target (0, b) = (0, 0, 11, 5), difference = (-1, -1, 0, -1), length^2 = 3, length = 1.732

embedding factor w = 13^(1/2)/2 = 1.803, w^2 = 3.25; the difference is shorter than w

embedding lattice: rank 6, covolume 13^2 * 13/4 = 549.25, normalised determinant = 2.862, squared = 8.189

vectors of the embedding lattice with length at most 2.862:

| (y, y', z) | length^2 | length |
|---|---:|---:|
| (1, 1, 0, 1, -1, 0) | 6.25 | 2.500 |
| (-1, 1, -1, 0, 0, -1) | 6.25 | 2.500 |
| (1, -1, 1, 0, 0, 1) | 6.25 | 2.500 |
| (-1, -1, 0, -1, 1, 0) | 6.25 | 2.500 |

w = (-s, e, 1) = (-1, -1, 0, -1, 1, 0), x*w = (1, -1, 1, 0, 0, 1), inner product = 0.0, both of length 2.5

the piece R*w is a square grid of spacing 2.5; the lattice around it has normalised determinant 2.862

reading the secret from the vector whose last pair is (1, 0): s = 1 + x

brute force over the 81 pairs (s, e) with coefficients in -1, 0, 1: 1 solution

## Part 2: a rotation of Z^2

Gram matrix [[5, 3], [3, 2]], determinant 1

integer (x, y) with 5x^2 + 6xy + 2y^2 = 1: [(-1, 1), (-1, 2), (1, -2), (1, -1)]

u1 = b1 - b2, u2 = b1 - 2 b2, inner product 0: an orthonormal basis

## Part 3: exponents (all are log2 of a count)

| n | n^3 | n^(log2 n) | 2^(n/8) |
|---:|---:|---:|---:|
| 256 | 2^24 | 2^64 | 2^32 |
| 1,024 | 2^30 | 2^100 | 2^128 |
| 4,096 | 2^36 | 2^144 | 2^512 |
| 65,536 | 2^48 | 2^256 | 2^8,192 |
| 1,048,576 | 2^60 | 2^400 | 2^131,072 |

| m | 4 log^2 m | T exponent with the log log term | 0.146 m | 0.1235 m |
|---:|---:|---:|---:|---:|
| 256 | 256 | 362 | 37 | 32 |
| 1,024 | 400 | 543 | 150 | 126 |
| 4,096 | 576 | 759 | 598 | 506 |
| 8,192 | 676 | 879 | 1196 | 1012 |
| 16,384 | 784 | 1008 | 2392 | 2023 |

the T exponent drops below 0.146 m at m = 5,552

the T exponent drops below 0.1235 m at m = 6,864

rank 1,024: lambda = 40, d = 25,600, kappa = 43, copies N = 2 mu w^(kappa - 2) = 2^841.1

ML-KEM-512: n = 256, module rank k = 5: sampling rank > n^(52*25) = 256^1,300 = 2^10,400

decimal digits of 2^10400: 3,131

entries of a Gram matrix of that rank: 2^20,800

sampler bound D^(4 log D + 4 log log 4D) at D = 2^10400: 2^433,195,134; the 4 log^2 D part alone: 2^432,640,000; log^2 D: 108,160,000

| set | lattice rank 2k + 1 | log2 of the sampler's rank | log2 of the bound for one sample | known quantum attack |
|---|---:|---:|---:|---:|
| ML-KEM-512 | 5 | 10,400 | 433,195,134 | 107 |
| ML-KEM-768 | 7 | 20,384 | 1,663,197,036 | 166 |
| ML-KEM-1024 | 9 | 33,696 | 4,543,708,866 | 232 |

4 log2(10,402) = 53.4; 41,600 + that = 41,653.4

ratios 1024 to 512: known 2.17, rank exponent 3.24

10^120 = 2^398.6; 10^90 = 2^299.0; 10^80 = 2^265.8

| set | paper's k = d + m | (k^2 * 8 + k^4)^2 | k * n |
|---|---:|---:|---:|
| ML-KEM-512 | 4 | 147,456 | 1,024 |
| ML-KEM-768 | 6 | 2,509,056 | 1,536 |
| ML-KEM-1024 | 8 | 21,233,664 | 2,048 |

256^(1/7) = 2.21

| set | d | bound | sigma^2 | B^4 | n must exceed | q >= 18 d sigma^2 n | q >= 11 d B_inf^2 n |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML-KEM-512 | 2 | 3 | 1.5 | 36 | 2,290 | 13,824 | 50,688 |
| ML-KEM-768 | 3 | 2 | 1.0 | 16 | 1,148 | 13,824 | 33,792 |
| ML-KEM-1024 | 4 | 2 | 1.0 | 16 | 1,277 | 18,432 | 45,056 |

4*10^4 (ln 256 + 2)^4 = 129,639,642

10 (ln 256 + 2) = 75.45; its fourth power = 32,409,910

ML-KEM-512: q^(d/2) >= 2 (10 (ln n + 2))^(2d) needs q >= 64,819,821; that is 19,471 times 3329

ML-KEM-768: q^(d/2) >= 2 (10 (ln n + 2))^(2d) needs q >= 51,447,526; that is 15,454 times 3329

ML-KEM-1024: q^(d/2) >= 2 (10 (ln n + 2))^(2d) needs q >= 45,834,535; that is 13,768 times 3329

13 * 256 = 3328, and q = 3329 = 13 * 256 + 1

ML-KEM-512: typical length of (s, e) = 39.19, q^(1/2) = 57.70, ratio 0.679
ML-KEM-768: typical length of (s, e) = 39.19, q^(1/2) = 57.70, ratio 0.679
ML-KEM-1024: typical length of (s, e) = 45.25, q^(1/2) = 57.70, ratio 0.784

n = 2^29 = 536,870,912: 2,097,152 times 256; q >= 13 n = 6,979,321,856, 33 bits per coefficient

public vector of 2 polynomials: 2 * 536,870,912 * 33 bits = 4.43 GB (ML-KEM-512: 2 * 256 * 12 bits = 768 bytes)

time bound there: 2^(c * 29^2) = 2^(841 c); known attacks scaled with n: 2^224,395,264

| log2 n | sampler bound at rank n^1300 | 107 n / 256 |
|---:|---:|---:|
| 8 | 433,195,134 | 107 |
| 16 | 1,731,753,457 | 27,392 |
| 24 | 3,895,623,183 | 7,012,352 |
| 29 | 5,687,452,515 | 224,395,264 |
| 32 | 6,924,793,302 | 1,795,162,112 |
| 34 | 7,817,288,346 | 7,180,648,448 |
| 35 | 8,283,816,203 | 14,361,296,896 |
| 36 | 8,763,864,274 | 28,722,593,792 |

the two meet at log2 n = 34.1, n = 18,930,585,744

