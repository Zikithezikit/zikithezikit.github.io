---
title: "X-Wing: X25519 and ML-KEM-768 in One KEM"
date: 2026-12-04 08:00:00 +0200
author: yoav
description: "X-Wing hashes an X25519 secret and an ML-KEM-768 secret into one 32-byte key that holds if either scheme holds. The hash takes 134 bytes and skips the 1,088-byte ML-KEM ciphertext. A toy hybrid shows by hand why that is safe."
lang: en
categories: [cryptography, post-quantum]
tags: [x-wing, ml-kem, x25519, hybrid-kem, post-quantum-cryptography, key-encapsulation, pykyber, python]
pin: false
math: true
mermaid: false
media_subpath: /assets/images/x-wing-hybrid-kem/
image:
  path: cover.jpg
  alt: "A squadron of X-wing starfighters flying through clouds, wings open in an X"
---

## 01. The question

ML-KEM is the post-quantum key-encapsulation mechanism NIST standardised in 2024 [\[1\]](#ref-1). It is young. Elliptic-curve Diffie-Hellman has had decades of analysis, and a large quantum computer would break it [\[2, sec. 7\]](#ref-2). The usual answer is to run both and derive one key from the two. If the new scheme turns out weak, the old one still protects the key. If a quantum computer arrives, the new one does [\[3, sec. 1\]](#ref-3).

X-Wing is one such hybrid. It combines X25519 with ML-KEM-768 and hashes the result with SHA3-256. It is specified in an Internet-Draft of the Crypto Forum Research Group, version 11, dated 23 September 2026. It is not an RFC yet [\[4\]](#ref-4). Its security proof is a 2024 paper by Barbosa, Connolly, Duarte, Kaiser, Schwabe, Varner and Westerbaan [\[3\]](#ref-3).

A hybrid can be broken by its hash even when both halves are sound. The hash has to cover enough of what crossed the wire. X-Wing hashes 134 bytes and leaves out the largest value of all, the 1,088-byte ML-KEM ciphertext. This post works out why that is enough. Section 06 does it by hand, on a hybrid small enough for a pencil.

I added X-Wing to pykyber in version 3.0.0 [\[5\]](#ref-5). Section 10 checks it against the draft.

> Toy numbers are made up and computed by a script. "Measured" means my own measurement with pykyber 3.0.0 and Python 3.14 on an Intel Core i7-7700. Sizes come from the draft, RFC 7748 and FIPS 203.
{: .prompt-info }

## 02. What are the two halves?

The first half is X25519. The function takes a 32-byte secret $$k$$ and a 32-byte point coordinate $$u$$ on Curve25519, and returns 32 bytes. The curve is defined over the integers modulo $$2^{255} - 19$$, and its base point has $$u = 9$$ [\[2, sec. 4.1, sec. 5\]](#ref-2). Alice sends $$\mathrm{X25519}(a, 9)$$ and Bob sends $$\mathrm{X25519}(b, 9)$$. Both then hold the same value [\[2, sec. 6.1\]](#ref-2):

$$
\mathrm{X25519}(a,\ \mathrm{X25519}(b, 9)) = \mathrm{X25519}(b,\ \mathrm{X25519}(a, 9))
$$

X-Wing uses this as a KEM. Alice's value is a long-lived public key $$\mathit{pk}_X$$. Bob makes a fresh secret $$\mathit{ek}_X$$ for every exchange, and his value is the ciphertext [\[4, sec. 5.4\]](#ref-4):

$$
\mathit{ct}_X = \mathrm{X25519}(\mathit{ek}_X, 9), \qquad \mathit{ss}_X = \mathrm{X25519}(\mathit{ek}_X, \mathit{pk}_X)
$$

The second half is ML-KEM-768. It builds a shared key from noisy linear equations, and I worked through a toy version of it in [the Kyber post](/posts/kyber-crystal-cryptography/). It gives a ciphertext $$\mathit{ct}_M$$ and a secret $$\mathit{ss}_M$$.

X-Wing puts the two side by side. The public key is the ML-KEM key followed by the X25519 key, and the ciphertext is the ML-KEM ciphertext followed by Bob's X25519 value [\[4, sec. 5.2, sec. 5.4\]](#ref-4).

| | Public key | Ciphertext | Shared secret |
|---|---:|---:|---:|
| X25519 | 32 | 32 | 32 |
| ML-KEM-768 | 1,184 | 1,088 | 32 |
| X-Wing | 1,216 | 1,120 | 32 |

_Sizes in bytes. X25519 from RFC 7748 [\[2, sec. 5\]](#ref-2), ML-KEM-768 from FIPS 203 [\[1, p. 39\]](#ref-1), X-Wing from the draft [\[4, sec. 5.1\]](#ref-4). The X-Wing row is the sum of the two above it, except for the secret._

![Alice sends Bob a 1,216-byte public key made of the ML-KEM-768 key and the X25519 key. Bob answers with a 1,120-byte ciphertext made of the ML-KEM-768 ciphertext and his X25519 key. Both then hash the two secrets, Bob's X25519 key, Alice's X25519 key and a label into 32 bytes](round-trip.png){: w="1850" h="952" .shadow }
_The two messages of X-Wing. Sizes are from section 5.1 of the draft._

The draft aims for 128-bit security. Its authors write that there is no peer-reviewed evidence that ML-KEM-512 falls short of that. They chose ML-KEM-768 anyway, to hedge against future cryptanalytic improvements [\[4, sec. 1.2\]](#ref-4).

## 03. Why is hashing the two secrets not enough?

The obvious way to join two secrets is to hash them together:

$$
\mathit{ss} = H(k_1 \mathbin{\Vert} k_2)
$$

Giacon, Heuer and Poettering showed in 2018 that this is not secure for every pair of KEMs. The X-Wing paper retells the attack [\[3, sec. 3\]](#ref-3).

The security goal for a KEM is called IND-CCA. The attacker holds a target ciphertext and wants its secret. She may ask for the decapsulation of any other ciphertext, and still must learn nothing about the target.

Now take a hybrid where the first KEM has this flaw: from a ciphertext $$c_1$$ it is easy to make a different ciphertext $$c_1'$$ that decapsulates to the same $$k_1$$. The target is $$(c_1, c_2)$$. The attacker asks for the decapsulation of $$(c_1', c_2)$$. That is a different ciphertext, so the question is allowed. The answer is

$$
H(k_1 \mathbin{\Vert} k_2)
$$

and that is the target's secret. The second KEM can be perfect and it does not help.

The fix from the 2018 paper is to hash the ciphertexts as well [\[3, sec. 1\]](#ref-3):

$$
\mathit{ss} = H(k_1 \mathbin{\Vert} k_2 \mathbin{\Vert} c_1 \mathbin{\Vert} c_2)
$$

Now $$(c_1', c_2)$$ hashes to something else. The price is the size of the hash input. An ML-KEM-768 ciphertext is 1,088 bytes.

## 04. What does X-Wing hash?

X-Wing hashes five things [\[4, sec. 5.3\]](#ref-4):

$$
\mathit{ss} = \text{SHA3-256}(\mathit{ss}_M \mathbin{\Vert} \mathit{ss}_X \mathbin{\Vert} \mathit{ct}_X \mathbin{\Vert} \mathit{pk}_X \mathbin{\Vert} \text{label})
$$

The label is six ASCII bytes, `5c2e2f2f5e5c` in hexadecimal. The draft writes them on two lines:

```text
\./
/^\
```

![Five fields in a row: the ML-KEM secret, the X25519 secret, Bob's X25519 key, Alice's X25519 key, each 32 bytes, and a 6-byte label. They go into SHA3-256, which gives the 32-byte shared secret. The 1,088-byte ML-KEM ciphertext stands apart and is not hashed](combiner.png){: w="1850" h="848" .shadow }
_The combiner of section 5.3 of the draft. The widths are not to scale._

The input is 4 × 32 + 6 = 134 bytes. SHA3-256 takes its input in blocks of 136 bytes, so the whole combiner is one block [\[3, sec. 2\]](#ref-3). Python's `hashlib` reports the 136 as `sha3_256().block_size`.

The paper gives a reason for each X25519 field [\[3, sec. 2\]](#ref-3). $$\mathit{pk}_X$$ guards against attacks on many keys at once. $$\mathit{ct}_X$$ has to stay, because X25519 has the flaw of section 03: a second ciphertext with the same secret is easy to make.

The ML-KEM ciphertext is missing. The paper proves that ML-KEM does not have the flaw, and calls the property ciphertext second preimage resistance, C2PRI. It holds even for an attacker who knows the ML-KEM secret key [\[3, sec. 1\]](#ref-3).

The property comes from how ML-KEM decapsulates. FIPS 203 describes it [\[1, pp. 33-34\]](#ref-1). Here $$\mathit{ek}$$ is the public key, $$\mathit{dk}$$ the secret key, and $$z$$ a random value stored in the secret key:

$$
\begin{aligned}
m' &= \mathrm{Decrypt}(\mathit{dk}, c) \\
(K', r') &= G(m' \mathbin{\Vert} H(\mathit{ek})) \\
c' &= \mathrm{Encrypt}(\mathit{ek}, m', r') \\
\text{output} &= \begin{cases} K' & \text{if } c' = c \\ J(z \mathbin{\Vert} c) & \text{otherwise} \end{cases}
\end{aligned}
$$

Alice decrypts, then encrypts the result again with randomness derived from the message itself. She accepts only if she gets back the exact ciphertext she was sent. For each message there is one ciphertext that passes. Every other ciphertext gets a key made from $$z$$ and from the ciphertext, which is called implicit rejection.

So a changed $$\mathit{ct}_M$$ changes $$\mathit{ss}_M$$, and $$\mathit{ss}_M$$ is in the hash. The ciphertext is covered without being hashed.

> The shortcut is only proved for ML-KEM. The draft says the combiner cannot be assumed secure with other KEMs [\[4, sec. 6\]](#ref-4).
{: .prompt-warning }

## 05. What is proved?

The paper has two theorems, one for a classical attacker and one for a quantum attacker. They are proved for a general construction in section 6 and applied to X-Wing in section 7 [\[3, sec. 6, sec. 7\]](#ref-3).

Against a classical attacker, with SHA3-256 modelled as a random oracle:

$$
\mathrm{Adv}^{\text{IND-CCA}}_{\text{X-Wing}}(\mathcal{A}) \le 2\Delta_N + \mathrm{Adv}^{\text{SDH}}_{N}(\mathcal{B}) + \mathrm{Adv}^{\text{C2PRI}}_{\text{ML-KEM}}(\mathcal{C})
$$

In words: an attacker on X-Wing gives an attacker $$\mathcal{B}$$ on the strong Diffie-Hellman problem in the X25519 group, or an attacker $$\mathcal{C}$$ who finds a second ML-KEM ciphertext. $$\Delta_N$$ is a statistical term of the group. ML-KEM appears only through C2PRI. Its secrecy is not assumed here.

Against a quantum attacker, with SHA3-256 assumed to be a pseudorandom function:

$$
\mathrm{Adv}^{\text{IND-CCA}}_{\text{X-Wing}}(\mathcal{A}) \le \mathrm{Adv}^{\text{IND-CCA}}_{\text{ML-KEM}}(\mathcal{B}) + \mathrm{Adv}^{\text{IND-CCA}}_{\text{ML-KEM}}(\mathcal{C}) + \mathrm{Adv}^{\text{PRF}}_{H}(\mathcal{D}) + \mathrm{Adv}^{\text{PRF}}_{H}(\mathcal{E}) + 2\delta
$$

Here $$\delta$$ bounds the chance that ML-KEM decapsulation fails. X25519 does not appear at all.

The draft puts both in one sentence: X-Wing is secure if SHA3 is secure, and either X25519 or ML-KEM-768 is secure [\[4, sec. 6\]](#ref-4).

## 06. A hybrid small enough to do by hand

The toy keeps every step of X-Wing and shrinks the parts.

| | X-Wing | Toy |
|---|---|---|
| Diffie-Hellman half | X25519 on Curve25519 | powers of 2 modulo 23 |
| Lattice half | ML-KEM-768, $$q = 3329$$ | the toy of the Kyber post, $$q = 97$$ |
| Message inside the lattice half | 32 bytes | 1 bit |
| Each field of the hash | 32 bytes | 1 byte |
| Hash | SHA3-256 | SHA3-256 |

_The toy's sizes are my choice. All of its numbers are made up or computed by `toy.py`._

The hash is the one step a pencil cannot do. `hashlib` does it in one line, and section 11 has the line.

### Alice's keys

For the Diffie-Hellman half Alice picks the secret $$\mathit{sk}_X = 6$$:

$$
\mathit{pk}_X = 2^{6} \bmod 23 = 64 \bmod 23 = 18
$$

For the lattice half she reuses the key of the Kyber post. The matrix $$\mathbf{A}$$ is public, $$\mathbf{s}$$ is her secret, and $$\mathbf{b} = \mathbf{A}\mathbf{s} + \mathbf{e} \bmod 97$$:

$$
\mathbf{A} = \begin{bmatrix} 31 & 58 & 12 \\ 76 & 5 & 90 \\ 44 & 63 & 27 \end{bmatrix},\quad
\mathbf{s} = \begin{bmatrix} 1 \\ -1 \\ 1 \end{bmatrix},\quad
\mathbf{b} = \begin{bmatrix} 83 \\ 64 \\ 7 \end{bmatrix}
$$

She also keeps a secret byte $$z = \texttt{5a}$$ for rejected ciphertexts. Her public key is $$(\mathbf{b}, \mathit{pk}_X) = ((83, 64, 7),\ 18)$$.

### Bob encapsulates

The Diffie-Hellman half. Bob picks $$\mathit{ek}_X = 9$$:

$$
\mathit{ct}_X = 2^{9} \bmod 23 = 512 \bmod 23 = 6, \qquad \mathit{ss}_X = 18^{9} \bmod 23 = 12
$$

The lattice half. Bob picks the bit $$m = 1$$. In the Kyber post Bob chose his small values freely. ML-KEM does not allow that. They are derived by hashing $$m$$ and the public key [\[1, p. 33\]](#ref-1). In the toy the hash input is four bytes: $$m$$, then 83, 64 and 7.

$$
\text{SHA3-256}(\texttt{01 53 40 07}) = \texttt{2a 1d cf 18 f0 67 ee 51}\ \ldots
$$

The first byte is the key, $$K = \texttt{2a} = 42$$. Each of the next seven bytes, taken modulo 3 and lowered by 1, is one small value:

$$
\mathbf{r} = (1, -1, -1), \qquad \mathbf{e}_1 = (-1, 0, 0), \qquad e_2 = -1
$$

Encryption is the same arithmetic as in the Kyber post. $$\mathbf{A}^{T}\mathbf{r}$$ is the first row of $$\mathbf{A}$$ minus the other two:

$$
\begin{aligned}
\mathbf{A}^{T}\mathbf{r} &= (31 - 76 - 44,\ 58 - 5 - 63,\ 12 - 90 - 27) = (-89, -10, -105) \\
\mathbf{u} &= (-90, -10, -105) \bmod 97 = (7, 87, 89) \\
v &= (83 - 64 - 7) - 1 + 48 = 59
\end{aligned}
$$

So $$\mathit{ct}_M = ((7, 87, 89),\ 59)$$ and $$\mathit{ss}_M = 42$$.

The combiner. Bob hashes ten bytes:

$$
\underbrace{\texttt{2a}}_{\mathit{ss}_M = 42}\ \underbrace{\texttt{0c}}_{\mathit{ss}_X = 12}\ \underbrace{\texttt{06}}_{\mathit{ct}_X = 6}\ \underbrace{\texttt{12}}_{\mathit{pk}_X = 18}\ \underbrace{\texttt{5c 2e 2f 2f 5e 5c}}_{\text{label}}
$$

SHA3-256 of these is `69e20367...`. That is the shared secret. Bob sends the ciphertext $$((7, 87, 89),\ 59,\ 6)$$.

### Alice decapsulates

The Diffie-Hellman half:

$$
\mathit{ss}_X = 6^{6} \bmod 23 = 46{,}656 \bmod 23 = 12
$$

The lattice half. Alice decrypts:

$$
\mathbf{s}^{T}\mathbf{u} = 7 - 87 + 89 = 9, \qquad w = 59 - 9 = 50
$$

50 is nearer to 48 than to 0, so the bit is 1. Then she does what section 04 describes. She hashes `01 53 40 07` herself, gets the same $$K = 42$$ and the same small values, and encrypts the bit 1 again. The result is $$((7, 87, 89),\ 59)$$, the ciphertext she was sent. She accepts $$K = 42$$.

Her ten bytes are the same as Bob's, and so is the hash.

| | Public key | Ciphertext | Secret |
|---|---|---|---|
| Diffie-Hellman half | 18 | 6 | 12 |
| Lattice half | (83, 64, 7) | (7, 87, 89), 59 | 42 |
| Together | (83, 64, 7), 18 | (7, 87, 89), 59, 6 | `69e20367...` |

_Computed with `toy.py`._

### Attack the Diffie-Hellman half

Mallory recorded the ciphertext. She replaces $$\mathit{ct}_X = 6$$ with $$23 - 6 = 17$$ and sends it to Alice:

$$
17^{6} \bmod 23 = (-6)^{6} \bmod 23 = 6^{6} \bmod 23 = 12
$$

Alice's secret 6 is even, so the minus sign disappears. Of the 22 possible values of $$\mathit{ct}_X$$, exactly two give 12 under her key: 6 and 17. X25519 secrets have the same shape. Every X25519 secret is a multiple of 8, and the curve has a cofactor of 8 [\[2, sec. 5, sec. 7\]](#ref-2).

A combiner that hashes only the two secrets computes the hash of `2a 0c` for both ciphertexts, `9ec4aa15...`. Alice decapsulates Mallory's ciphertext and uses the result. Whatever she does with it, she does it with the key of the recorded exchange.

![Mallory recorded a ciphertext whose X25519 part is 6. She sends Alice the same ciphertext with 17 in its place. Alice derives the hash of 42 and 12 for it, which is also the secret of the recorded ciphertext, because the hash did not include the X25519 part](naive-attack.png){: w="1850" h="952" .shadow }
_The attack on a combiner that hashes only the two secrets, with the toy's numbers._

X-Wing hashes $$\mathit{ct}_X$$. With 17 the third byte changes from `06` to `11`, and the secret changes from `69e20367...` to `703a42ab...`. Mallory learns nothing about the recorded key.

### Attack the lattice half

Mallory tries the other part. She changes $$v$$ from 59 to 60.

$$
w = 60 - 9 = 51
$$

51 still reads as the bit 1. The bare encryption of the Kyber post would hand Alice the same bit, and this would be a second ciphertext for the same secret.

Decapsulation does not stop there. Alice encrypts the bit 1 again and gets $$v = 59$$. She was sent 60. The ciphertexts differ, so she rejects, and her key is the first byte of a hash of $$z$$ and the ciphertext:

$$
\text{SHA3-256}(\texttt{5a 07 57 59 3c}) = \texttt{28}\ \ldots
$$

$$\mathit{ss}_M$$ is now 40 and not 42. The combiner's first byte changes, and the X-Wing secret becomes `60adfd58...`. The ML-KEM ciphertext was never hashed.

I ran every ciphertext that differs from the honest one in a single number. There are 384. Of these, 188 decrypt to the same bit, and all 188 are rejected by the re-encryption. One of the 384 lands on $$K = 42$$ again by chance, because the toy's key is a single byte with 256 values. The real key is 32 bytes.

### Back to full size

Every toy byte becomes 32 bytes, and the ten hashed bytes become 134. The two attacks are the two design decisions of X-Wing. The X25519 value is hashed because a second one is easy to make. The ML-KEM ciphertext is not hashed because re-encryption already ties it to $$\mathit{ss}_M$$.

## 07. What is in the 32-byte secret key?

The X-Wing secret key is a 32-byte seed. Everything else is derived from it [\[4, sec. 5.2\]](#ref-4):

$$
\begin{aligned}
d \mathbin{\Vert} z \mathbin{\Vert} \mathit{sk}_X &= \text{SHAKE256}(\mathit{sk},\ 96 \text{ bytes}) \\
(\mathit{pk}_M, \mathit{sk}_M) &= \text{ML-KEM-768.KeyGen\_internal}(d, z) \\
\mathit{pk}_X &= \mathrm{X25519}(\mathit{sk}_X, 9)
\end{aligned}
$$

![A 32-byte seed goes through SHAKE256 and comes out as 96 bytes: d, z and the X25519 secret key, 32 bytes each. d and z give the ML-KEM-768 key pair, and the X25519 secret key gives the X25519 public key. The two public keys together are the 1,216-byte X-Wing public key](seed.png){: w="1850" h="1068" .shadow }
_Key expansion, from section 5.2 of the draft._

An ML-KEM-768 decapsulation key alone is 2,400 bytes [\[1, p. 39\]](#ref-1). In the 2024 paper the X-Wing private key was that plus the two X25519 keys, 2,400 + 32 + 32 = 2,464 bytes [\[3, sec. 2\]](#ref-3). The draft switched to the seed in version 03 [\[4, app. G\]](#ref-4).

The saving has a cost. Decapsulation starts by running key generation again. The draft allows an implementation to keep the expanded key in memory, and forbids sending it to another implementation [\[4, sec. 5.5.1\]](#ref-4).

## 08. What does leaving out the ciphertext save?

With $$\mathit{ct}_M$$ the hash input would be 134 + 1,088 = 1,222 bytes. That is 9 blocks of 136 bytes where X-Wing uses 1.

The paper measured both variants in C with AVX2, on an Intel Core i7-11700K [\[3, sec. 8\]](#ref-3):

| CPU cycles | X-Wing | With $$\mathit{ct}_M$$ hashed | Ratio |
|---|---:|---:|---:|
| SHA3-256 alone | 1,774 | 12,586 | 7.09 |
| Encapsulation | 139,374 | 150,708 | 1.08 |
| Decapsulation | 116,930 | 128,336 | 1.10 |

_Cycle counts from the paper's figure 14 [\[3, sec. 8.2\]](#ref-3). The ratios are my division._

The steps are visible from Python too:

![Time of one SHA3-256 call against input length. The time is flat inside each 136-byte block and steps up at every multiple of 136. 134 bytes take 783 nanoseconds and 1,222 bytes take 3,341](sha3-steps.png){: w="1200" h="690" .shadow }
_Measured with Python's hashlib on an Intel Core i7-7700, best of 7 rounds of 20,000 calls. The time at 0 bytes is the cost of the call itself._

I measured 783 ns for 134 bytes and 3,341 ns for 1,222 bytes. The difference is 2.56 µs. One pykyber encapsulation takes 154 µs on the same machine, so hashing the ciphertext would add about 1.7% there. That is an estimate from two separate measurements. I did not build a variant of pykyber that hashes the ciphertext.

## 09. Is it the TLS hybrid?

No. TLS 1.3 has its own hybrid of the same two schemes, the group X25519MLKEM768 of RFC 10024 [\[6\]](#ref-6). The bytes on the wire have the same sizes as X-Wing's:

| | X-Wing | X25519MLKEM768 |
|---|---|---|
| Sent first | public key, 1,216 bytes | client share, 1,216 bytes |
| Sent back | ciphertext, 1,120 bytes | server share, 1,120 bytes |
| Result | SHA3-256 of 134 bytes, 32 bytes | the two secrets side by side, 64 bytes |
| Code point | 25722 requested | 4588 assigned |

_X-Wing from the draft [\[4, sec. 5.1, sec. 7\]](#ref-4). X25519MLKEM768 from RFC 10024 [\[6, sec. 4, sec. 7.1\]](#ref-6)._

TLS can use the two secrets as they are because the ciphertexts are mixed into its transcript hash [\[3, sec. 1\]](#ref-3). The RFC is explicit about it: "The security analysis relies crucially on the TLS 1.3 message transcript, and one cannot assume a similar hybridization is secure in other protocols" [\[6, sec. 6\]](#ref-6). Outside TLS the attack of section 03 applies.

X-Wing carries its own protection, so it works where there is no transcript. The draft names HPKE as a specific target, and also defines how to use X-Wing in TLS 1.3 [\[4, sec. 1.2, sec. 5.7\]](#ref-4). The requested code point is written there as 25519 + 203 = 25722 [\[4, sec. 7\]](#ref-4). The draft lists implementations in Apple CryptoKit, BoringSSL, Cloudflare's CIRCL and RustCrypto, among others [\[4, app. A\]](#ref-4).

## 10. Does pykyber do what the draft says?

pykyber is my Python package for ML-KEM, written in Rust. Version 3.0.0 adds the class `ML_KEM_768_X25519`, which is X-Wing as in version 11 of the draft. The ML-KEM and Keccak code is pykyber's own. X25519 comes from the `curve25519-dalek` crate [\[5\]](#ref-5).

The draft has three test vectors [\[4, app. C\]](#ref-4). For each one I ran two checks:

- pykyber, from the vector's seed, gives the vector's public key, and decapsulating the vector's ciphertext gives the vector's shared secret.
- The same secret comes out of separate pieces: SHAKE256 from `hashlib`, pykyber's plain `ML_KEM_768` class, a short X25519 written from RFC 7748 in `toy.py`, and one SHA3-256 call.

All three vectors pass both checks.

Then the two attacks of section 06, on the first vector:

| Change to the ciphertext | $$\mathit{ss}_M$$ | $$\mathit{ss}_X$$ | X-Wing secret |
|---|---|---|---|
| none | `7631eaf2...` | `1e53cb26...` | `d2df0522...` |
| last byte `15` to `95` | same | same | `7fa67766...` |
| first byte `b8` to `b9` | `25cf7121...` | same | `0a403cbc...` |

_Measured with pykyber 3.0.0. The script is `check_pykyber.py` in the site repository._

The second row sets the top bit of the last byte. X25519 ignores that bit by specification [\[2, sec. 5\]](#ref-2), so both partial secrets are unchanged. The X-Wing secret changes only because $$\mathit{ct}_X$$ is hashed. The third row changes one bit of the ML-KEM part. ML-KEM rejects it and returns a different $$\mathit{ss}_M$$.

Time per call:

| Class | Key generation | Encapsulation | Decapsulation |
|---|---:|---:|---:|
| `ML_KEM_768` | 56 µs | 59 µs | 73 µs |
| `ML_KEM_768_X25519` | 101 µs | 154 µs | 217 µs |

_Measured from Python, median of 7 rounds of 500 calls. One machine, one run._

The rows fit together. Key generation differs by 101 − 56 = 45 µs, which is one X25519 call and the SHAKE256. Encapsulation has two X25519 calls, so I expect 59 + 2 × 45 = 149 µs and saw 154. Decapsulation rebuilds the keys, then does both halves: 101 + 73 + 45 = 219 µs expected, 217 seen.

## 11. Try it

```bash
pip install pykyber
```

```python
from hashlib import sha3_256, shake_256
import pykyber

alice = pykyber.ML_KEM_768_X25519()
bob = pykyber.ML_KEM_768_X25519.encapsulate(alice.public_key)
assert alice.decapsulate(bob.ciphertext) == bob.shared_secret       # the same 32 bytes on both sides
print(len(alice.public_key), len(alice.secret_key), len(bob.ciphertext), len(bob.shared_secret))

seed = shake_256(alice.secret_key).digest(96)                       # d, z and sk_X
mlkem = pykyber.ML_KEM_768(seed=seed[:64])
assert mlkem.public_key == alice.public_key[:1184]                  # the ML-KEM half, rebuilt from the seed

flipped = bob.ciphertext[:-1] + bytes([bob.ciphertext[-1] ^ 0x80])  # a bit that X25519 ignores
assert alice.decapsulate(flipped) != bob.shared_secret              # the hash does not ignore it

print(sha3_256(bytes([42, 12, 6, 18]) + rb"\.//^" + b"\\").hexdigest()[:8])   # the toy of section 06
```

The output:

```text
1216 32 1120 32
69e20367
```

## Sources

<span id="ref-1"></span>\[1\] NIST (2024). _FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard_. [https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf)

<span id="ref-2"></span>\[2\] Langley, A., Hamburg, M., & Turner, S. (2016). _Elliptic Curves for Security_. RFC 7748. [https://www.rfc-editor.org/rfc/rfc7748](https://www.rfc-editor.org/rfc/rfc7748)

<span id="ref-3"></span>\[3\] Barbosa, M., Connolly, D., Duarte, J. D., Kaiser, A., Schwabe, P., Varner, K., & Westerbaan, B. (2024). _X-Wing: The Hybrid KEM You've Been Looking For_. IACR Communications in Cryptology, 1(1). [https://eprint.iacr.org/2024/039](https://eprint.iacr.org/2024/039)

<span id="ref-4"></span>\[4\] Connolly, D., Schwabe, P., & Westerbaan, B. E. (2026). _X-Wing: general-purpose hybrid post-quantum KEM_. Internet-Draft draft-connolly-cfrg-xwing-kem-11, 23 September 2026. [https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem/11/](https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem/11/)

<span id="ref-5"></span>\[5\] Haimov, Y. (2026). _pykyber 3.0.0_. [https://github.com/Zikithezikit/pykyber](https://github.com/Zikithezikit/pykyber)

<span id="ref-6"></span>\[6\] Kwiatkowski, K., Kampanakis, P., Westerbaan, B. E., & Stebila, D. (2026). _Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3_. RFC 10024. [https://www.rfc-editor.org/rfc/rfc10024](https://www.rfc-editor.org/rfc/rfc10024)

_Cover image: X-wing starfighters, from the [StarWars.com Databank](https://www.starwars.com/databank/x-wing-starfighter). © Lucasfilm Ltd. Cropped._
