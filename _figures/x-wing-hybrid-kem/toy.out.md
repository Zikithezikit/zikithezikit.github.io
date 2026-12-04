## The toy

DH half: pk_X = 2^6 mod 23 = 64 mod 23 = 18
ct_X = 2^9 mod 23 = 512 mod 23 = 6
ss_X = 18^9 mod 23 = 12; Alice: 6^6 mod 23 = 46656 mod 23 = 12

ML-KEM half: SHA3-256(01 53 40 07) starts 2a 1d cf 18 f0 67 ee 51
K = 0x2a = 42; bytes mod 3 minus 1: r = [1, -1, -1], e1 = [-1, 0, 0], e2 = -1
A^T r = [-89, -10, -105]; u = [7, 87, 89]; b.r = 12; v = 12 + -1 + 48 = 59 mod 97 = 59
Alice: s.u = 9, w = 59 - (9) = 50 mod 97 = 50, bit 1

combiner input (10 bytes): 2a 0c 06 12 5c 2e 2f 2f 5e 5c
ss = SHA3-256(...) = 69e20367a9513d99f314265fef1b9698b8c6f5c01991991fc26c956664b1e43a

| | Public key | Ciphertext | Secret |
|---|---|---|---|
| Diffie-Hellman half | 18 | 6 | 12 |
| ML-KEM half | (83, 64, 7) | (7, 87, 89), 59 | 42 |
| Together | (83, 64, 7), 18 | (7, 87, 89), 59, 6 | 69e20367... |

### Tamper 1: another ct_X

ct_X' = 23 - 6 = 17; 17^6 mod 23 = 12 (same as 12)
all ct_X that give ss_X = 12 under sk_X = 6: [6, 17]
naive  H(ss_M, ss_X):        9ec4aa15... for both
X-Wing with ct_X = 6:  69e20367...
X-Wing with ct_X = 17: 703a42ab...

### Tamper 2: another ct_M

v' = 60: w = 51, still bit 1. Re-encrypting bit 1 gives v = 59, not 60: rejected.
rejected key = first byte of SHA3-256(5a 07 57 59 3c) = 0x28 = 40 (the honest K is 42)
bare encryption (no re-encryption check) would return bit 1 again
384 ciphertexts differ from the honest one in one number: 188 decrypt to the same bit, 1 decapsulate to the same K (a one-byte key repeats by chance once in 256)
X-Wing with v' = 60: 60adfd58...

## Full size

X25519 matches the first test vector of RFC 7748 section 5.2
last byte of u: 4c -> cc (top bit set): same X25519 output, c3da55379de9c690...

combiner input: 4 x 32 + 6 = 134 bytes -> 1 block; with ct_M: 134 + 1088 = 1222 bytes -> 9 blocks
public key 1184 + 32 = 1216; ciphertext 1088 + 32 = 1120; seed 32 -> SHAKE256 -> 96 = 32 (d) + 32 (z) + 32 (sk_X)
ML-KEM-768 decapsulation key 2400 bytes; the first paper's X-Wing private key 2400 + 32 + 32 = 2464
paper, cycles: SHA3-256 12586 / 1774 = 7.09; encaps 150708 / 139374 = 1.081 (11334 cycles); decaps 128336 / 116930 = 1.098 (11406 cycles); hash difference 10812
HPKE code point: 25519 + 203 = 25722 = 0x647a
