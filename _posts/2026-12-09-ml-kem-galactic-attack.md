---
title: "The Galactic Attack: A Quantum Algorithm for the Maths Under ML-KEM"
date: 2026-12-09 08:00:00 +0200
author: yoav
description: "A 283-page paper gives a quantum algorithm for Module-LWE that is quasi-polynomial in the ring degree. At ML-KEM-512's size it has to work on lattices of rank above 2^10,400. A two-coefficient example finds the secret by hand."
lang: en
categories: [cryptography, post-quantum]
tags: [ml-kem, module-lwe, lattices, quantum-algorithms, post-quantum-cryptography, galactic-algorithms, lean, python]
pin: false
math: true
mermaid: false
media_subpath: /assets/images/ml-kem-galactic-attack/
image:
  path: cover.jpg
  alt: "The Whirlpool Galaxy seen face on, with two spiral arms of blue stars and pink gas and a smaller yellow galaxy at the end of one arm"
---

## 01. The question

On 30 November 2026 Anthropic published a 283-page paper with a quantum algorithm for Module-LWE [\[1\]](#ref-1) [\[2\]](#ref-2). Module-LWE is the maths problem under ML-KEM, the method NIST standardised in 2024 for two computers to agree on a secret key over an open network [\[3\]](#ref-3). ML-KEM is post-quantum, which means it's built to hold against quantum computers. It's already in TLS, Chrome, Safari, Signal, iMessage and OpenSSH [\[4\]](#ref-4).

The paper's only byline is the company. The repository that comes with it says an internal Claude model found the results and AI models wrote the machine-checked proofs [\[5\]](#ref-5).

The attacks used to set ML-KEM's parameters take time exponential in the size of the problem, with or without a quantum computer [\[6, p. 26\]](#ref-6). The new algorithm's time is quasi-polynomial in one of the problem's two size parameters. That growth rate is far below an exponential one, as section 04 shows.

The paper calls its own algorithms galactic: the growth rate is good and the cost at any real size is out of reach. It says they aren't practical for ML-KEM's parameter sets [\[1, pp. 1, 13\]](#ref-1). The Cryptography Incident Review Group has 21 members. Anthropic showed its results to several of them on 16 November, two weeks before the release. The group puts the cost for ML-KEM-512, the smallest of ML-KEM's three sizes, far above $$2^{1000}$$ quantum operations [\[7\]](#ref-7). In the conservative count used to set ML-KEM's parameters, the best known attack costs about $$2^{118}$$ operations on an ordinary computer and $$2^{107}$$ on a quantum one [\[6, p. 21\]](#ref-6).

Section 07 solves a two-coefficient instance by hand with the paper's method. Sections 09 to 11 put ML-KEM's real sizes into the paper's own formulas.

> Costs here are powers of 2. One more in the exponent doubles the cost, and ten more multiply it by about 1,000.
{: .prompt-info }

## 02. What does ML-KEM rest on?

Take a system of linear equations in whole numbers, with everything reduced modulo a number $$q$$. Reducing modulo $$q$$ means keeping the remainder after division by $$q$$, like `%` in Python: 15 modulo 13 is 2, and $$-2$$ modulo 13 is 11. The matrix $$A$$ is public and random. The list $$s$$ is secret and its entries are small:

$$
b = A s \pmod q
$$

Given $$A$$ and $$b$$, finding $$s$$ is school algebra. Now add a second secret list of small numbers, the error $$e$$:

$$
b = A s + e \pmod q
$$

Finding $$s$$ is now the learning with errors problem, LWE. The error is small, but elimination multiplies it until it buries the answer.

ML-KEM uses a compact version. Each entry of $$A$$, $$s$$ and $$e$$ is a polynomial instead of a number, in the ring

$$
\begin{aligned}
R_q &= \Z_q[x] / (x^n + 1) \\
n &= 256, \quad q = 3329
\end{aligned}
$$

An element of $$R_q$$ is a polynomial with 256 coefficients, each from 0 to 3,328. Polynomials multiply the usual way, and then every $$x^{256}$$ is replaced by $$-1$$ [\[3, p. 5\]](#ref-3). The matrix $$A$$ is $$k \times k$$. The lists $$s$$ and $$e$$ have $$k$$ polynomials each, with coefficients between $$-\eta_1$$ and $$\eta_1$$. That's Module-LWE of rank $$k$$ over a ring of degree $$n$$: $$k$$ is the number of polynomials in $$s$$, and $$n$$ is the number of coefficients in each. I went through ML-KEM's own steps in [the Kyber post](/posts/kyber-crystal-cryptography/).

| Parameter set | $$k$$ | $$\eta_1$$ | coefficients in $$s$$ | public key | ciphertext |
|---|---:|---:|---:|---:|---:|
| ML-KEM-512 | 2 | 3 | 512 | 800 | 768 |
| ML-KEM-768 | 3 | 2 | 768 | 1,184 | 1,088 |
| ML-KEM-1024 | 4 | 2 | 1,024 | 1,568 | 1,568 |

_Sizes in bytes, from FIPS 203, tables 2 and 3 [\[3, p. 39\]](#ref-3). The coefficient count is $$kn$$. The public key is $$b$$ plus a 32-byte seed that rebuilds $$A$$ [\[3, p. 30\]](#ref-3)._

The problem has two size knobs, the degree $$n$$ and the rank $$k$$. ML-KEM keeps $$n = 256$$ in every parameter set and raises $$k$$ for more security. In the Kyber specification, moving between security levels is mostly a matter of changing $$k$$ [\[6, p. 11\]](#ref-6).

The polynomials keep the keys small. FrodoKEM-640 is built on plain LWE, with numbers for entries, and aims at the same security level as ML-KEM-512. Its public key is 9,616 bytes against 800 [\[8, pp. 24, 25\]](#ref-8). The polynomials also give the problem extra structure for an attacker to use.

## 03. How hard was it thought to be?

A lattice is a regular grid of points: all whole-number combinations of a few fixed vectors, called a basis. The pairs $$(y, y')$$ with $$y' \equiv Ay \pmod q$$ form one. The secret puts the public pair $$(0, b)$$ unusually close to one of its points, $$(s, As)$$. Solving LWE means finding a close or short vector in a lattice of about a thousand dimensions for ML-KEM-512 [\[6, p. 21\]](#ref-6).

The best known method is lattice reduction. It turns a basis of long, skewed vectors into one of shorter ones. Its inner step finds a shortest vector exactly in blocks of $$\beta$$ dimensions, and that step dominates the cost. Bigger blocks give shorter vectors and cost more. The Kyber specification counts the cost of one call on an ordinary computer, called classical, and on a quantum one [\[6, pp. 25, 26\]](#ref-6):

$$
\begin{aligned}
2^{0.292\,\beta} &\quad \text{classically} \\
2^{0.265\,\beta} &\quad \text{on a quantum computer}
\end{aligned}
$$

| Parameter set | block size $$\beta$$ | classical cost | quantum cost |
|---|---:|---:|---:|
| ML-KEM-512 | 406 | $$2^{118}$$ | $$2^{107}$$ |
| ML-KEM-768 | 626 | $$2^{183}$$ | $$2^{166}$$ |
| ML-KEM-1024 | 878 | $$2^{256}$$ | $$2^{232}$$ |

_From table 4 of the Kyber round-3 specification [\[6, p. 21\]](#ref-6). The block size is the one the attack needs for that parameter set. Each cost counts a single call of the inner step, so it's a deliberately low estimate._

For ML-KEM-512, $$0.292 \times 406 = 118.6$$ and $$0.265 \times 406 = 107.6$$. The table prints 118 and 107.

A quantum computer changes the constant from 0.292 to 0.265 and nothing else. The cost stays exponential. For RSA and elliptic curves it's different: Shor's algorithm factors and takes discrete logarithms in polynomial time on a quantum computer [\[9\]](#ref-9).

These attacks also ignore the polynomials. The specification analyses Module-LWE as if it were plain LWE, since the strongest attacks it had on record made no use of the polynomials [\[6, p. 25\]](#ref-6).

## 04. What is quasi-polynomial time?

Running times are sorted by how they grow with a size $$n$$. For a constant $$c$$:

$$
\underbrace{n^{c}}_{\text{polynomial}} \qquad\quad \underbrace{n^{c \log_2 n}}_{\text{quasi-polynomial}} \qquad\quad \underbrace{2^{c n}}_{\text{exponential}}
$$

In a quasi-polynomial the exponent grows too, but only as fast as a logarithm. Since $$n = 2^{\log_2 n}$$,

$$
n^{\log_2 n} = \left(2^{\log_2 n}\right)^{\log_2 n} = 2^{(\log_2 n)^2}
$$

The paper counts every bound of the form $$2^{(\log_2 n)^c}$$ as quasi-polynomial [\[1, p. 4\]](#ref-1). For $$n = 256$$ the logarithm is 8, so $$256^{8} = 2^{64}$$. Here are three functions, one of each kind:

| $$n$$ | $$n^3$$ | $$n^{\log_2 n}$$ | $$2^{n/8}$$ |
|---:|---:|---:|---:|
| 256 | $$2^{24}$$ | $$2^{64}$$ | $$2^{32}$$ |
| 1,024 | $$2^{30}$$ | $$2^{100}$$ | $$2^{128}$$ |
| 4,096 | $$2^{36}$$ | $$2^{144}$$ | $$2^{512}$$ |
| 65,536 | $$2^{48}$$ | $$2^{256}$$ | $$2^{8{,}192}$$ |
| 1,048,576 | $$2^{60}$$ | $$2^{400}$$ | $$2^{131{,}072}$$ |

At $$n = 256$$ the exponential is the smaller of the two on the right. The quasi-polynomial becomes the smaller one near $$n = 720$$, so in the table it's smaller from 1,024 on.

Richard Lipton described algorithms in this position in a 2010 blog post, under a name he credits to Ken Regan. In Lipton's sense an algorithm is galactic when it wins on paper as inputs grow but nobody ever runs it [\[10\]](#ref-10). Usually that's because it would win only on inputs larger than any that occur. The paper uses the word for its own algorithms [\[1, p. 13\]](#ref-1).

## 05. What does the paper claim?

The result for Module-LWE is Theorem 9.1 [\[1, p. 42\]](#ref-1). The paper's letters differ from ML-KEM's. Here $$k$$ stays ML-KEM's rank, and $$K = 2k$$ counts the polynomials in $$s$$ and $$e$$ together. For a degree $$n$$ that's a power of two, the theorem gives a quantum algorithm that recovers $$s$$ and $$e$$ from $$A$$ and $$b$$ in time at most

$$
2^{\,C\,(K^2 \log_2 n \,+\, K^4)^2} \cdot \ell^{\,C}
$$

Here $$\ell$$ is the length of the input in bits and $$C$$ is a constant. The paper doesn't give it a value.

Multiply the bracket out:

$$
\begin{aligned}
(K^2 \log_2 n + K^4)^2 = {} & K^4 (\log_2 n)^2 \\
& + 2K^6 \log_2 n + K^8
\end{aligned}
$$

Hold $$K$$ fixed and let $$n$$ grow. The first term wins, and $$2^{C K^4 (\log_2 n)^2}$$ is $$n^{C K^4 \log_2 n}$$, the quasi-polynomial of section 04. Now hold $$n$$ fixed and let $$K$$ grow. The last term wins, and $$2^{C K^8}$$ grows faster than any exponential in $$K$$.

The theorem is narrower than a break of ML-KEM in four ways:

- It needs a quantum computer. The review group passes on Anthropic's report that its work turned up no faster attack for ordinary computers on any widely used lattice scheme [\[7\]](#ref-7).
- It needs the polynomial structure. For plain LWE the paper's bounds are above the exponential ones already known, and it claims no speed-up there [\[1, p. 49\]](#ref-1).
- It has conditions on $$q$$, $$n$$ and the size of the secrets. Section 10 checks them against ML-KEM.
- Its bound is asymptotic. It says how the running time grows with $$n$$, up to a constant the paper leaves open.

The theorem sets aside a group of instances and bounds the chance of landing in it. On every other instance each run returns the secret or reports failure, and it reports failure at most half the time [\[1, p. 42\]](#ref-1). The bound on the set-aside group is small only when $$n$$ is large, as section 10 shows.

The same paper has algorithms for short vectors in module lattices, for Module-SIS and for part of the NTRU problem [\[1, p. 3\]](#ref-1).

## 06. Where does a secret hide in a lattice?

The algorithm looks for a part of the lattice that's denser than the rest.

Density needs a measure. A lattice of rank $$r$$ has $$r$$ independent directions, so its rank is its number of dimensions. Its determinant $$\det L$$ is the volume of one cell of the grid. The paper uses the normalised determinant [\[1, p. 5\]](#ref-1):

$$
\operatorname{nd}(L) = (\det L)^{1/r}
$$

It's the side of a cube with the same volume as one cell, so it's the typical spacing between neighbouring points.

Take the lattice in the plane with basis $$(1, 0)$$ and $$(0, 9)$$. A cell is a 1 by 9 rectangle, so $$\det L = 9$$ and $$\operatorname{nd}(L) = \sqrt{9} = 3$$. The points on the horizontal axis form a lattice of their own, of rank 1 and spacing 1. That row is three times denser than the lattice it sits in.

![A lattice of points in three rows. Inside a row the points are 1 apart and the rows are 9 apart. One cell is a 1 by 9 rectangle, the same area as a 3 by 3 square, so the typical spacing is 3 and a row is 3 times denser than the lattice](dense-row.png){: w="1200" h="690" .shadow }
_The lattice with basis (1, 0) and (0, 9). The row through the origin is its densest sublattice._

A lattice with no sublattice denser than itself is called semistable. The square grid $$\Z^2$$ is one. When a lattice isn't semistable, the largest of its densest sublattices is the destabilising sublattice. Flatten the lattice along it, find the densest piece of what's left, and repeat. The chain of sublattices this gives is the canonical filtration, due to Stuhler and Grayson [\[1, p. 5\]](#ref-1). In the 1 by 9 lattice, flattening the row leaves points 9 apart on a line. A line of evenly spaced points has nothing denser inside it, so the chain is

$$
0 \;\subset\; \text{the row} \;\subset\; L
$$

The paper's algorithm computes this chain. Give a Module-LWE lattice one more polynomial, as section 07 does, and the secret sits in the first step of the chain when $$s$$ and $$e$$ are short enough [\[1, p. 10\]](#ref-1). An ordinary computer can already approximate the chain, in time exponential in the lattice's dimension [\[1, p. 49\]](#ref-1). That's the growth rate of the attacks in section 03.

## 07. A Module-LWE instance small enough to do by hand

Shrink everything: $$n = 2$$, $$q = 13$$ and $$k = 1$$, so $$a$$, $$s$$ and $$e$$ are one polynomial each. The ring is the polynomials $$c_0 + c_1 x$$ with $$x^2 = -1$$. Take

$$
a = 2 + 4x, \qquad s = 1 + x, \qquad e = -x
$$

Then

$$
\begin{aligned}
a \cdot s &= (2 + 4x)(1 + x) \\
&= 2 + 6x + 4x^2 = -2 + 6x \\
b &= a \cdot s + e = -2 + 5x \\
&\equiv 11 + 5x \pmod{13}
\end{aligned}
$$

The public values are $$a = 2 + 4x$$ and $$b = 11 + 5x$$. The task is to find $$s$$.

### The lattice of the public key

Take all pairs of polynomials $$(y, y')$$ with $$y' \equiv a \cdot y \pmod{13}$$. Written as coefficients, a pair is four whole numbers, so this is a lattice of rank 4. Any $$y$$ is allowed, and $$y'$$ is then fixed up to multiples of 13 in its two coefficients. The lattice keeps one point in every $$13 \times 13 = 169$$ of the grid $$\Z^4$$, so one cell has volume 169. The typical spacing is

$$
\operatorname{nd} = 169^{1/4} = \sqrt{13} \approx 3.61
$$

One of its shortest vectors is $$y = -1 + 2x$$ with $$y' = 3$$, since $$(2 + 4x)(-1 + 2x) = -10 \equiv 3$$. Its squared length is $$1 + 4 + 9 = 14$$, a length of 3.74. That's more than 3.61, so no line in the lattice is denser than the whole. A computer search finds no denser plane or three-dimensional slice either. The lattice is semistable, and its chain is $$0 \subset L$$.

### The point near the target

The pair $$(s,\ a \cdot s) = (1 + x,\ 11 + 6x)$$ is in the lattice. The pair $$(0, b) = (0,\ 11 + 5x)$$ is public and isn't in it, but it's close:

$$
\begin{aligned}
(0, b) - (s,\ a \cdot s) &= (-s,\ e) \\
&= (-1 - x,\ -x)
\end{aligned}
$$

As coefficients that's $$(-1, -1, 0, -1)$$, of length $$\sqrt{3} \approx 1.73$$. Lattice points are typically 3.61 apart, so $$(0, b)$$ sits right next to one of them. Finding $$s$$ is finding that point.

### One more polynomial

The paper turns a close point into a dense piece by adding one polynomial $$z$$ that counts how many times $$b$$ is used. The new lattice is all triples $$(y, y', z)$$ with

$$
y' \equiv a \cdot y + z \cdot b \pmod{13}
$$

The paper calls it the embedding lattice. The coefficients of $$z$$ are weighted by $$\sqrt{13}/2 \approx 1.80$$, half the typical spacing above [\[1, p. 10\]](#ref-1). Lengths in the embedding lattice are

$$
\lVert (y, y', z) \rVert^2 = \lvert y \rvert^2 + \lvert y' \rvert^2 + \tfrac{13}{4}\,\lvert z \rvert^2
$$

where $$\lvert\cdot\rvert^2$$ is the sum of the squared coefficients. The rank is now 6. Here $$y$$ and $$z$$ are free and $$y'$$ is again fixed up to multiples of 13, which gives 169 as before. The weight stretches both coefficients of $$z$$ by $$\sqrt{13}/2$$, which multiplies the volume by $$13/4$$. A cell has volume $$169 \times \tfrac{13}{4} = 549.25$$, and the typical spacing is $$549.25^{1/6} \approx 2.86$$.

The secret gives a triple in this lattice. Take $$v = (-s,\ e,\ 1)$$. It satisfies the condition, because $$a \cdot (-s) + 1 \cdot b = e$$ modulo 13. Its squared length is

$$
\lVert v \rVert^2 = \underbrace{1 + 1}_{-s} + \underbrace{0 + 1}_{e} + \underbrace{\tfrac{13}{4}}_{z = 1} = 6.25
$$

so its length is 2.5, below the typical spacing of 2.86.

Multiplying by $$x$$ turns $$c_0 + c_1 x$$ into $$-c_1 + c_0 x$$. It swaps the two coefficients and flips one sign, so lengths don't change. Multiplying all three parts of a triple by $$x$$ keeps the condition true, so the result is in the lattice too:

$$
x \cdot v = (1 - x,\ 1,\ x)
$$

It's perpendicular to $$v$$. To check, multiply matching coefficients, with the weight $$\tfrac{13}{4}$$ on those of $$z$$, and add:

$$
\begin{aligned}
y:&\quad (-1)(1) + (-1)(-1) = 0 \\
y':&\quad (0)(1) + (-1)(0) = 0 \\
z:&\quad \tfrac{13}{4}\,\bigl((1)(0) + (0)(1)\bigr) = 0
\end{aligned}
$$

The total is 0, so the two are at a right angle.

The two vectors $$v$$ and $$x \cdot v$$ span a square grid of spacing 2.5 inside a lattice whose typical spacing is 2.86. That grid is the dense piece. One short vector brought a second with it. In ML-KEM, with $$n = 256$$, one brings 255 more.

### Reading the secret

A computer search over small coefficients, the script in section 15, finds every vector of this lattice shorter than 2.86. There are four:

| $$y$$ | $$y'$$ | $$z$$ | squared length |
|---|---|---|---:|
| $$-1 - x$$ | $$-x$$ | $$1$$ | 6.25 |
| $$1 - x$$ | $$1$$ | $$x$$ | 6.25 |
| $$1 + x$$ | $$x$$ | $$-1$$ | 6.25 |
| $$-1 + x$$ | $$-1$$ | $$-x$$ | 6.25 |

Each row can be checked by hand against $$y' \equiv a \cdot y + z \cdot b$$. They're $$v$$, $$x \cdot v$$ and their negatives. The row with $$z = 1$$ has $$y = -s$$, so

$$
s = 1 + x
$$

A brute-force check over all 81 pairs $$(s, e)$$ with coefficients in $$\{-1, 0, 1\}$$ finds this one solution and no other.

The paper proves the general version. Suppose $$(s, e)$$ together is shorter than half the typical spacing of the densest piece of the lattice of the public key. Then the piece that holds the secret is the first step of the canonical filtration of the embedding lattice [\[1, p. 10\]](#ref-1). Here the densest piece is the whole lattice, and the test is $$1.73 < 1.80$$.

ML-KEM fails this test. ML-KEM-512's $$(s, e)$$ has 1,024 coefficients with an average square of 1.5, so its typical length is $$\sqrt{1{,}536} \approx 39$$. The lattice of its public key has typical spacing $$\sqrt{3329} \approx 57.7$$, as the toy's had $$\sqrt{13}$$, and its densest piece is at least that dense. Half of 57.7 is 28.85. For that case the paper has a second theorem, Theorem C, which returns a short list that contains the secret once $$n$$ is large enough [\[1, pp. 50, 73\]](#ref-1). Section 10 asks whether 256 is large enough.

## 08. How does the algorithm find the dense piece?

The search in section 07 tried every short combination. That can't scale. In ML-KEM-512's embedding lattice a vector is five polynomials, two for $$y$$, two for $$y'$$ and one for $$z$$, which is $$5 \times 256 = 1{,}280$$ dimensions. The toy's had three polynomials and 6 dimensions. The paper replaces the search with four ideas.

![A chain of four boxes: a Module-LWE instance, the embedding lattice with one more polynomial, the canonical filtration that finds the dense piece, and the secret read from it. Under the filtration box are two more: integral forms on lattices built from tensor products, of rank above 2 to the 10,400 for ML-KEM-512, and under that the quantum Gaussian sampler, whose bound at that rank is about 2 to the 433,000,000 steps for one sample](pipeline.png){: w="1970" h="1120" .shadow }
_The paper's algorithm for finding the Module-LWE secret. The numbers in red are for ML-KEM-512._

### Whole numbers as a proof

Lengths can be measured in more than one way, as section 07 did when it counted $$z$$ at $$\tfrac{13}{4}$$. The inner product of two vectors multiplies matching coordinates, with their weights, and adds. A vector's squared length is its inner product with itself. Call a way of measuring integral when every inner product of two lattice vectors is a whole number. The paper's name for it is an integral form.

For any sublattice, the squared volume of a cell is the determinant of the table of inner products of its basis vectors. With an integral form those are whole numbers, so the determinant is a whole number too. It's positive, so it's at least 1. Every sublattice then has typical spacing at least 1 [\[1, p. 92\]](#ref-1).

The grid $$\Z^2$$ shows it. Every inner product is a whole number, so every sublattice has typical spacing at least 1. The grid's own spacing is 1. Nothing inside it is denser, so it's semistable.

The paper makes this a general tool. Suppose an integral form is never more than $$M$$ times the true squared length. Then every sublattice has true typical spacing at least $$1/\sqrt{M}$$ [\[1, p. 92\]](#ref-1). Such a form is a certificate. It proves that no piece of the lattice is denser than a stated amount, and an ordinary computer can check it.

The algorithm keeps improving its certificate, which means lowering $$M$$. When a step can't lower it, the step returns a sublattice, and that sublattice is a step of the canonical filtration [\[1, p. 9\]](#ref-1).

### Bigger lattices built from the small one

One form on the lattice itself isn't enough, because a dense piece of rank $$g$$ isn't a single vector. In a larger lattice it is. For two vectors $$(u_1, u_2)$$ and $$(w_1, w_2)$$ in the plane, the wedge product is the single number $$u_1 w_2 - u_2 w_1$$. Up to its sign, it's the area of the parallelogram they span. In general the wedge product of $$g$$ vectors is one vector, in a larger space, whose length is the cell volume of the piece they span. The paper puts its integral forms on lattices of this kind, built from tensor products of the embedding lattice and called Weyl modules [\[1, p. 9\]](#ref-1).

Tensor products multiply ranks: two copies of a rank-5 lattice give rank 25. The paper uses many factors. Each factor adds the same amount to the estimate of how dense a piece is, while the error in that estimate grows only like the logarithm of the number of factors [\[1, pp. 92, 102\]](#ref-1). With enough factors the error is small next to the estimate. A Weyl module is only a part of the full product, and its rank grows like a fixed power of the number of factors. When a vector of the embedding lattice has $$2k + 1$$ polynomials, every run that finishes calls the quantum sampler, which this section's final subsection covers, on lattices of rank above $$n^{52(2k+1)^2}$$ [\[1, p. 154\]](#ref-1).

### Down a tower of rings

The algorithm also works over a smaller ring inside $$\Z[x]/(x^n + 1)$$, of half the degree. That ring contains another of half its degree, and so on down. One of its steps works on two polynomials per vector. Over the ring below that's four, and the algorithm calls itself there [\[1, p. 9\]](#ref-1). For $$n = 256$$ the degrees go 128, 64, 32, 16, 8, 4, 2, 1. At degree 1 the ring is the whole numbers, and that step is the two-dimensional reduction that goes back to Gauss.

### The quantum step

The integral forms are computed from random lattice points with a bell-shaped distribution, called discrete Gaussian samples [\[1, p. 9\]](#ref-1). Drawing them is the job of the quantum computer. The rest of the algorithm is classical.

The sampler works on integral lattices, and at its core is a search for vectors of length exactly 1 [\[1, p. 8\]](#ref-1). Take the basis vectors $$(2, 1)$$ and $$(1, 1)$$. The squared length of $$i\,(2, 1) + j\,(1, 1)$$ is

$$
5i^2 + 6ij + 2j^2
$$

Setting it to 1 has the whole-number solutions $$(i, j) = \pm(1, -1)$$ and $$\pm(1, -2)$$. They give the vectors $$(1, 0)$$ and $$(0, -1)$$ and their negatives. The skewed basis was hiding the plain grid $$\Z^2$$. With two dimensions you find that by trying. With $$D$$ dimensions the paper quotes $$2^{0.146D}$$ for the best classical method, which rests on an unproven assumption, and $$2^{0.1235D}$$ for a quantum computer with quantum access to a large memory [\[1, p. 14\]](#ref-1).

A vector $$u$$ of length 1 in an integral lattice gives the lattice a mirror symmetry. It moves a point $$p$$ to

$$
p - 2\,\langle p, u \rangle\, u
$$

The map sends lattice points to lattice points, because the inner product $$\langle p, u \rangle$$ is a whole number. The mirrors belong to a group of symmetries that the lattice hides, and finding unit vectors becomes what's called a hidden subgroup problem. Shor's algorithm solves a problem of that kind in polynomial time [\[9\]](#ref-9). For the groups that come up here, the paper's method needs a quasi-polynomial number of copies of a quantum state [\[1, p. 8\]](#ref-1).

A quantum computer can hold many values at once, each with a weight, until it's measured. That's a superposition. The paper's main quantum object is one over all the bases of the lattice, which it calls a class state. The algorithm prepares many copies and combines them, much as Kuperberg's sieve does for a related problem [\[1, p. 8\]](#ref-1). For a lattice of rank $$D$$ the number of copies is, to leading order [\[1, p. 39\]](#ref-1),

$$
(D^2)^{2\log_2 D} = D^{4\log_2 D} = 2^{4(\log_2 D)^2}
$$

With the lower-order term, the paper's bound for the sampler on an integral lattice of rank $$D$$ is

$$
T(D) = D^{\,4\log_2 D \,+\, 4\log_2\log_2 4D}
$$

times a polynomial in the length of the input [\[1, p. 4\]](#ref-1). That's quasi-polynomial in $$D$$, where the earlier bounds were exponential. A later part of the paper proves a smaller bound, $$D^{2\log_2 D}$$ times a polynomial [\[1, pp. 192, 197\]](#ref-1). The Module-LWE theorems are stated with $$T(D)$$ [\[1, p. 44\]](#ref-1), so that's the one I use below.

## 09. What does it cost at ML-KEM's size?

The paper itself gives the sampler's rank for ML-KEM-512 [\[1, p. 49\]](#ref-1). With $$k = 2$$, the secret and the error have four polynomials between them, and the extra one of section 07 makes five. Some of the lattices the sampler runs on then have rank above

$$
n^{52 \cdot 5^2} = 256^{1{,}300} = 2^{8 \times 1{,}300} = 2^{10{,}400}
$$

That number is a rank: the count of coordinates in one lattice vector. Written out it has 3,131 decimal digits. The table of inner products that describes such a lattice has $$2^{10{,}400} \times 2^{10{,}400} = 2^{20{,}800}$$ entries.

For scale, Seth Lloyd estimated what the observable universe can have computed since it began: at most $$10^{120}$$ elementary operations on $$10^{90}$$ bits [\[11\]](#ref-11). In powers of two that's $$2^{399}$$ operations and $$2^{299}$$ bits.

The paper's bound for one sample on a lattice of rank $$D$$ is $$T(D)$$ from section 08. For $$D = 2^{10{,}400}$$ its exponent is

$$
\begin{aligned}
\log_2 T(D) &= \log_2 D \cdot \bigl(4\log_2 D \\
&\qquad\qquad + 4\log_2\log_2 4D\bigr) \\
&= 10{,}400 \times (41{,}600 + 53.4) \\
&\approx 433{,}000{,}000
\end{aligned}
$$

The bound for drawing one sample is about $$2^{433{,}000{,}000}$$ steps. That's my arithmetic on the paper's two formulas, at the smallest rank the paper guarantees. The lattices are at least that big, so the paper's bound for them is at least this large. The bound itself could come down with a sharper analysis. The smaller bound of section 08 already halves the exponent, to about 216 million.

The review group made its own estimate, with AI models helping to tune the attack and with assumptions tilted in the attacker's favour. It concludes that breaking ML-KEM-512 this way would take far more than $$2^{1000}$$ quantum operations [\[7\]](#ref-7).

The quantum sampler is far from practical on small lattices too. For rank $$D = 1{,}024$$ the paper counts about $$2^{840}$$ copies of the class state in one run of its main quantum circuit. For the task of section 08, finding the hidden grid, the exponential methods cost about $$2^{150}$$ and $$2^{126}$$ at that rank. The copy count drops below them only above a rank of about 8,800 and 10,900 [\[1, p. 40\]](#ref-1).

Ralf Riedinger, a physicist at the University of Hamburg, turned copy counts like these into energy and time in a preprint the next day [\[12\]](#ref-12). Preparing one class state needs a minimum product of energy and time. He works with the leaner construction from the later part of the paper, which breaks even with the exponential methods near ranks 6,000 and 7,300. His estimate is that from a rank of roughly 250 up, the states can't all be prepared with the matter inside the cosmic horizon in the time left before the last stars form. So the sampler only pulls ahead at ranks where it couldn't finish in that time. He limits the claim to the algorithm exactly as published, and adds that it says nothing about how secure ML-KEM is. The preprint hasn't been peer reviewed.

![Six exponents of 2 on a logarithmic axis. The best known quantum attack on ML-KEM-512 is 2 to the 107. Every operation the universe has had time to perform is 2 to the 399. The reviewers' floor for the new attack is above 2 to the 1,000. One lattice the new attack samples from has rank above 2 to the 10,400, its table of numbers has more than 2 to the 20,800 entries, and the paper's bound for one sample at that rank is about 2 to the 433,000,000](cost-ladder.png){: w="1200" h="780" .shadow }
_The exponents of this section on one logarithmic axis._

## 10. Do the theorems apply at n = 256?

Theorem 9.1 has two conditions on the modulus [\[1, p. 42\]](#ref-1). ML-KEM has $$k$$ secret polynomials and $$k$$ error polynomials. Write $$\sigma^2$$ for a bound on the average square of a coefficient, and $$\ln$$ for the natural logarithm. For ML-KEM's shape the conditions are

$$
\begin{aligned}
q^{\,k/2} &\;\ge\; 2\,\bigl(10\,(\ln n + 2)\bigr)^{2k} \\
q^{\,1/2} &\;\ge\; 3\,\sigma\sqrt{2kn}
\end{aligned}
$$

For ML-KEM-512, $$k = 2$$ and $$\ln 256 = 5.545$$, so the first condition becomes $$q \ge 2 \times 75.45^4$$, about 64.8 million. Squaring the second gives $$q \ge 18\,\sigma^2 k n$$. ML-KEM-512's coefficients have $$\sigma^2 = \eta_1/2 = 1.5$$, which gives $$18 \times 1.5 \times 2 \times 256 = 13{,}824$$.

Then there's the group of instances the theorem sets aside. A bound of 1 or more on the chance of landing in it says nothing, because no chance is above 1. The bound is below 1 only when $$n$$ is large enough, and the paper gives that threshold in a remark [\[1, p. 42\]](#ref-1). The last column of the table is that threshold.

| Parameter set | first condition: $$q \ge$$ | second condition: $$q \ge$$ | bound below 1: $$n >$$ |
|---|---:|---:|---:|
| ML-KEM-512 | 64,819,821 | 13,824 | 2,290 |
| ML-KEM-768 | 51,447,526 | 13,824 | 1,148 |
| ML-KEM-1024 | 45,834,535 | 18,432 | 1,277 |

_My arithmetic on the conditions of Theorem 9.1 and Remark 9.2, with $$\sigma^2 = \eta_1/2$$ and coefficients of size at most $$\eta_1$$. ML-KEM has $$q = 3329$$ and $$n = 256$$._

ML-KEM misses every entry: 3329 is below both thresholds for $$q$$, and 256 is below the threshold for $$n$$. The theorem lets me pick a larger $$\sigma$$, which lowers the third column and raises the second. No choice passes the first two. Theorem 9.1 says nothing about any ML-KEM parameter set.

What the paper does claim is about families. Keep a parameter set's $$k$$ and error sizes, let $$n$$ grow, and take a prime $$q \ge 13n$$. ML-KEM's own modulus sits on that line, since $$3329 = 13 \times 256 + 1$$. Theorem C, the list version from section 07, covers these families once $$n$$ is large enough [\[1, p. 50\]](#ref-1). The paper doesn't say how large.

The Lean proof that comes with the paper, the subject of section 12, names a threshold that's enough. Its statement for ML-KEM-like families gives key recovery with

$$
\begin{aligned}
n &\ge 2^{29} \\
13n &\le q \le 2^{n} \\
\text{time} &\le 2^{\,c\,(\log_2 n)^2}
\end{aligned}
$$

Here $$n$$ is a power of two, $$q$$ is a prime, $$c$$ is a constant it doesn't give, and a fraction $$2^{-n/2^{17}}$$ of keys is left out [\[5\]](#ref-5). The degree $$2^{29}$$ is 536,870,912, about 2.1 million times ML-KEM's. A modulus of $$13n$$ needs 33 bits there. A public vector shaped like ML-KEM-512's, two polynomials, would take $$2 \times 536{,}870{,}912 \times 33$$ bits, which is 4.43 GB. ML-KEM-512's takes 768 bytes.

## 11. Where would the new algorithm win?

### A larger degree

Hold ML-KEM-512's $$k$$ and raise $$n$$. For the attacks known today I assume the exponent grows in proportion to $$n$$, starting from the quantum figure of section 03: $$107 \times n/256$$. For the new algorithm I take the bound $$T$$ for one sample at the smallest rank the paper guarantees, $$n^{1{,}300}$$, as in section 09.

| $$n$$ | new algorithm, one sample | attacks known today |
|---:|---:|---:|
| $$2^{8}$$ | $$2^{433{,}195{,}134}$$ | $$2^{107}$$ |
| $$2^{16}$$ | $$2^{1{,}731{,}753{,}457}$$ | $$2^{27{,}392}$$ |
| $$2^{24}$$ | $$2^{3{,}895{,}623{,}183}$$ | $$2^{7{,}012{,}352}$$ |
| $$2^{29}$$ | $$2^{5{,}687{,}452{,}515}$$ | $$2^{224{,}395{,}264}$$ |
| $$2^{34}$$ | $$2^{7{,}817{,}288{,}346}$$ | $$2^{7{,}180{,}648{,}448}$$ |
| $$2^{35}$$ | $$2^{8{,}283{,}816{,}203}$$ | $$2^{14{,}361{,}296{,}896}$$ |

_Today's attacks are scaled in proportion to $$n$$, which is my assumption. The other column is the bound for one sample, and the algorithm draws many._

![Two curves of the cost exponent against the ring degree. Attacks known today start at 107 for degree 256 and double with every doubling of the degree. The paper's bound for one sample starts near 433 million and grows slowly. They cross near a degree of 2 to the 34. A dashed line marks 2 to the 29, where the machine-checked statement starts](crossover.png){: w="1200" h="720" .shadow }
_The two columns of the table as curves. Both axes are logarithmic._

The curves cross just above $$n = 2^{34}$$, a degree of about 19 billion, where both exponents are near 7.9 billion. That's where one bound meets one estimate. The algorithm draws many samples, from lattices at least that big, so it isn't a promise of a win there. With the smaller sampler bound of section 08 the crossing moves to about $$n = 2^{33}$$. At $$n = 2^{29}$$, where the machine-checked statement starts, the bound is still the larger of the two.

### More polynomials

Hold $$n = 256$$ and raise $$k$$, which is what ML-KEM does. A vector of the embedding lattice has $$2k + 1$$ polynomials, and the sampler's lattices have rank above $$256^{52(2k+1)^2}$$.

| Parameter set | $$2k + 1$$ | sampler's rank | one sample | known attack |
|---|---:|---:|---:|---:|
| ML-KEM-512 | 5 | $$2^{10{,}400}$$ | $$2^{433{,}195{,}134}$$ | $$2^{107}$$ |
| ML-KEM-768 | 7 | $$2^{20{,}384}$$ | $$2^{1{,}663{,}197{,}036}$$ | $$2^{166}$$ |
| ML-KEM-1024 | 9 | $$2^{33{,}696}$$ | $$2^{4{,}543{,}708{,}866}$$ | $$2^{232}$$ |

_The sampler's rank in the first row is the paper's [\[1, p. 49\]](#ref-1). The other rows and the bound for one sample are my arithmetic with the same formulas. The known attack is the quantum figure of section 03._

From ML-KEM-512 to ML-KEM-1024 the known attack's exponent grows 2.2 times. The exponent of the new bound grows 10.5 times. The sampler's rank has $$(2k+1)^2$$ in its exponent, and $$T$$ squares the logarithm of that rank. So the bound's exponent grows with the fourth power of $$2k + 1$$.

The paper says the same in general terms. The embedding lattice has $$(2k+1)\,n$$ dimensions. The paper's bounds are above $$2^{(2k+1)n}$$ once $$2k + 1$$ is above $$n^{1/7}$$, and an ordinary computer already approximates the chain in time exponential in $$(2k+1)\,n$$ [\[1, p. 49\]](#ref-1). For $$n = 256$$, $$n^{1/7}$$ is 2.21. ML-KEM-512 starts at 5.

The speed-up is in the degree, which ML-KEM keeps at 256. ML-KEM raises $$k$$ instead, where the new bound is worst. The review group and the Kyber team both make this point [\[7\]](#ref-7) [\[13\]](#ref-13). For the algorithm as published the large ranks can't be dodged, because every run that finishes calls the sampler on lattices at least this big [\[1, p. 154\]](#ref-1). A version with smaller parameters would be a different algorithm.

## 12. How was a 283-page proof checked?

A long proof of a quantum algorithm for lattices has gone wrong before. In April 2024 Yilei Chen posted one for related lattice problems. Eight days later he updated it: step 9 of the algorithm had a bug and he had no fix. Hongxun Wu and, separately, Thomas Vidick had spotted it [\[14\]](#ref-14).

This paper came with a machine-checked proof. The repository proves the results of this paper, and of three more released with it, in Lean 4. Two remarks are left out, and a file lists where the Lean statements differ from the printed ones [\[5\]](#ref-5). Lean is a proof assistant. Every step of a proof is checked by a small program, the kernel, that knows only the rules of logic.

I count 4,328 Lean files and 894,633 lines. For this paper the README lists 81 main statements and 104 further ones [\[5\]](#ref-5). The algorithms are written for a model quantum computer whose definition takes roughly a thousand lines of Lean, and running time is counted in that model's steps. A separate checker, Comparator, runs the proofs of the listed statements through Lean's kernel and again through a second kernel written independently. The papers' lemmas are checked by the ordinary Lean build alone, and so are the statements that tie the Lean programs to the algorithms in the paper. A full build needs a bit more than an hour on a 12-core machine.

A kernel check settles one thing: the Lean statements follow from the Lean definitions. It doesn't settle whether those statements say what the paper says in English. The README is direct about it: "That the statements say what the papers say is for the reader to judge" [\[5\]](#ref-5). It also says AI models have gone through the Lean statements side by side with the papers. Comparing statements is a much smaller job than checking 283 pages of proof, and people still have to do it. The threshold $$n \ge 2^{29}$$ in section 10 shows why. It's in the Lean statement and not in the paper.

Human review has started. Anthropic showed the results to several members of the review group on 16 November [\[7\]](#ref-7). One of them, Noah Stephens-Davidowitz, wrote in a comment on Scott Aaronson's blog the day after the release that he and his colleagues hadn't yet worked through the whole algorithm [\[15\]](#ref-15). In a statement on 3 December NIST said it had looked at the results and still trusts its post-quantum standards [\[16\]](#ref-16). The team behind Kyber and Dilithium wrote that Anthropic hadn't approached them directly [\[13\]](#ref-13). They added that, by Anthropic's own account, the classical attacks people already know still beat the new one by a wide margin, and that it's too early to say where it leads.

As of 9 December 2026 I haven't found a report of an error in the paper.

## 13. What about the other three papers?

The release has three more papers, of 114, 95 and 49 pages [\[5\]](#ref-5). Their main results are about plain lattices, without the polynomial structure, and they point the other way. Each one is a new reason to believe plain LWE is hard.

The reasons are reductions. A reduction shows that anyone who breaks a scheme can also solve a lattice problem that nobody knows how to solve, on every lattice. The harder the problem it reaches, the more the reduction is worth.

- Paper 2 shows that solving random instances of SIS, a sibling of LWE, gives a way to find, in every lattice, a vector within a polynomial factor of the shortest. With a quantum computer the same holds for LWE. Earlier reductions of this kind reached other versions of the problem, or only special lattices.
- Paper 3 shows that any method that tells LWE samples from uniformly random ones can be used, on a quantum computer, to find a short vector of the dual lattice. The dual is the set of points whose inner product with every lattice point is a whole number, and its short vectors are what the known dual attack is built from.
- Paper 4 shows that a version of Regev's encryption scheme is safe from classical attackers unless the length of a lattice's shortest vector can be estimated to within a factor close to the dimension $$N$$. A smaller factor is a harder problem. The earlier classical result needed a factor of about $$N^2$$, and the quantum one about $$N^{1.5}$$.

These are statements about growth rates too. Paper 2 itself warns that its reductions say nothing useful at real parameter sizes [\[5, paper 2, p. 7\]](#ref-5).

The review group counts the three papers, together with Anthropic's report that it found no better attack on plain lattices, as real support for the plain-lattice schemes in use [\[7\]](#ref-7). Anthropic's announcement makes the same split. It reads the Module-LWE result as a weak sign that lattices with the polynomial structure may have flaws still to be found, and says the other three papers leave it more confident in plain ones [\[2\]](#ref-2). The price of plain lattices is the one from section 02: FrodoKEM-640's public key is 12 times the size of ML-KEM-512's.

## 14. What should change in practice?

For ML-KEM today, nothing changes. Trail of Bits recommends no immediate action [\[4\]](#ref-4), and NIST stands by its standards [\[16\]](#ref-16). The review group's recommendations are about hedging [\[7\]](#ref-7):

- Don't slow the move to post-quantum cryptography. RSA and elliptic curves fall to quantum computers far smaller than this attack would need.
- Use the strongest parameter set the application can afford.
- Pair schemes whose security comes from unrelated maths.
- Build systems where replacing one scheme with another is a quick change.

The group also urges NIST and other standards bodies to make a wider spread of public-key designs a priority, and to accept that some will be less efficient.

ML-KEM-768 and ML-KEM-1024 differ from ML-KEM-512 in $$k$$. That's where the new bound climbs fastest, as section 11 shows. NIST already recommends ML-KEM-768 as the default [\[3, p. 40\]](#ref-3).

A hybrid runs two key exchanges and mixes the two keys, so an attacker has to break both. The common one in TLS today is X25519MLKEM768, which pairs ML-KEM-768 with X25519, an elliptic-curve key exchange. [X-Wing](/posts/x-wing-hybrid-kem/) combines the same two schemes in its own way. It covers a classical break of ML-KEM. It doesn't cover a quantum one, because a quantum computer breaks X25519 with Shor's algorithm [\[9\]](#ref-9). A hedge against a quantum attack on lattices needs a second post-quantum scheme on different maths. NIST selected one in March 2025: HQC, which is built on error-correcting codes [\[17, pp. 1, 10\]](#ref-17).

> A second story from the same week is easy to mix with this one. On 2 December the NSA advised owners of national security systems to speed up their move to post-quantum cryptography [\[18\]](#ref-18). On 5 December Anthropic and OpenAI said that advice referred to weaknesses they had found in currently deployed cryptography and reported to the US government. According to their statement, NIST's post-quantum standards aren't touched by those weaknesses, which have nothing to do with the lattice papers [\[19\]](#ref-19).
{: .prompt-warning }

What's open is whether the cost comes down. The review group thinks better versions of the attack are likely soon, and wants to know whether any of them will make the standards themselves cheaper to attack [\[7\]](#ref-7). Anthropic says it tried to push the algorithm far enough to endanger the schemes in use today, and failed [\[2\]](#ref-2). Stephens-Davidowitz writes that shortcuts such as heuristics do cut the cost. By his account, nothing he, his colleagues or their AI tools came up with cuts it far enough for a real attack. Scott Aaronson added to his post that he doesn't like trusting a scheme that's safe only because an attack's constants are enormous, since such constants have a habit of shrinking [\[15\]](#ref-15). Lipton's 2010 post lists reasons a galactic algorithm still matters. Two of them: its methods can feed into algorithms people do run, and it can knock down a lower bound that people had conjectured [\[10\]](#ref-10).

## 15. Try it

The script needs only Python. It builds $$b$$ from $$s$$ and $$e$$, then finds $$s$$ again without them: it searches the embedding lattice for vectors shorter than the typical spacing and reads the secret from the one with $$z = 1$$. The last two lines redo the count of section 09.

```python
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
```

The output:

```text
b = (11, 5)
(-1, -1) (0, -1) (1, 0) 6.25
s = (1, 1)
(-1, 1) (-1, 0) (0, -1) 6.25
(1, -1) (1, 0) (0, 1) 6.25
(1, 1) (0, 1) (-1, 0) 6.25
10400.0 20800.0 433195134
```

The four vectors are the rows of the table in section 07, in another order. A pair $$(c_0, c_1)$$ stands for the polynomial $$c_0 + c_1 x$$. The last line holds three exponents of 2: the rank that some of the sampler's lattices exceed, the size of a table of inner products at that rank, and the bound for one sample.

## Sources

<span id="ref-1"></span>\[1\] Anthropic (2026). _Galactic quasi-polynomial quantum algorithms for integral and module lattices_. November 2026, 283 pages. [https://github.com/anthropics/formal-math/blob/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf](https://github.com/anthropics/formal-math/blob/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf)

<span id="ref-2"></span>\[2\] Anthropic (2026). Announcement of the four lattice papers. X, 30 November 2026. [https://x.com/AnthropicAI/status/2127538548119339339](https://x.com/AnthropicAI/status/2127538548119339339)

<span id="ref-3"></span>\[3\] NIST (2024). _FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard_. [https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf)

<span id="ref-4"></span>\[4\] Ryan, K. (2026). _Answering your questions about Anthropic's lattice cryptography results_. Trail of Bits Blog, 1 December 2026. [https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/)

<span id="ref-5"></span>\[5\] Anthropic (2026). _Four papers on lattices: a Lean 4 formalization_. The README, `docs/departures.md`, `PaperDefs/P01/Cases.lean` and papers 2 to 4. [https://github.com/anthropics/formal-math/tree/main/lattices](https://github.com/anthropics/formal-math/tree/main/lattices)

<span id="ref-6"></span>\[6\] Avanzi, R., Bos, J., Ducas, L., Kiltz, E., Lepoint, T., Lyubashevsky, V., Schanck, J. M., Schwabe, P., Seiler, G., & Stehlé, D. (2021). _CRYSTALS-Kyber: Algorithm Specifications and Supporting Documentation_, version 3.02. [https://pq-crystals.org/kyber/data/kyber-specification-round3-20210804.pdf](https://pq-crystals.org/kyber/data/kyber-specification-round3-20210804.pdf)

<span id="ref-7"></span>\[7\] Cryptography Incident Review Group (2026). _Initial Assessment of Anthropic's Findings on Lattice Cryptography_. 30 November 2026. [https://cirg.org/statements/1/](https://cirg.org/statements/1/). The member list is at [https://cirg.org/](https://cirg.org/)

<span id="ref-8"></span>\[8\] Alkim, E., Bos, J. W., Ducas, L., Longa, P., Mironov, I., Naehrig, M., Nikolaenko, V., Peikert, C., Raghunathan, A., & Stebila, D. (2021). _FrodoKEM: Learning With Errors Key Encapsulation. Algorithm Specifications and Supporting Documentation_. 4 June 2021. [https://frodokem.org/files/FrodoKEM-specification-20210604.pdf](https://frodokem.org/files/FrodoKEM-specification-20210604.pdf)

<span id="ref-9"></span>\[9\] Shor, P. W. (1997). _Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer_. SIAM Journal on Computing, 26(5). [https://arxiv.org/abs/quant-ph/9508027](https://arxiv.org/abs/quant-ph/9508027)

<span id="ref-10"></span>\[10\] Lipton, R. J. (2010). _Galactic Algorithms_. Gödel's Lost Letter and P=NP, 23 October 2010. [https://rjlipton.com/2010/10/23/galactic-algorithms/](https://rjlipton.com/2010/10/23/galactic-algorithms/)

<span id="ref-11"></span>\[11\] Lloyd, S. (2002). _Computational capacity of the universe_. Physical Review Letters, 88, 237901. [https://arxiv.org/abs/quant-ph/0110141](https://arxiv.org/abs/quant-ph/0110141)

<span id="ref-12"></span>\[12\] Riedinger, R. (2026). _Thermodynamic limits of a quasi-polynomial quantum algorithm for module lattices_. arXiv:2612.02416. [https://arxiv.org/abs/2612.02416](https://arxiv.org/abs/2612.02416)

<span id="ref-13"></span>\[13\] Lyubashevsky, V., for the CRYSTALS team (2026). _Anthropic's quantum lattice algorithm_. NIST pqc-forum, 1 December 2026. [https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/No-cfdfij_M](https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/No-cfdfij_M)

<span id="ref-14"></span>\[14\] Chen, Y. (2024). _Quantum Algorithms for Lattice Problems_. IACR ePrint 2024/555. [https://eprint.iacr.org/2024/555](https://eprint.iacr.org/2024/555)

<span id="ref-15"></span>\[15\] Aaronson, S. (2026). _Now It Can Be Told_. Shtetl-Optimized, 30 November 2026, with comment 111 by N. Stephens-Davidowitz. [https://scottaaronson.blog/?p=10405](https://scottaaronson.blog/?p=10405)

<span id="ref-16"></span>\[16\] NIST (2026). _NIST Statement on Implications of Recent Research on Cryptographic Security_. 3 December 2026. [https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security](https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security)

<span id="ref-17"></span>\[17\] Alagic, G., et al. (2025). _Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process_. NIST IR 8545. [https://doi.org/10.6028/NIST.IR.8545](https://doi.org/10.6028/NIST.IR.8545)

<span id="ref-18"></span>\[18\] NSA (2026). _NSA Advises Immediate Transition to Post-Quantum Cryptography to Protect National Security Systems_. Press release, 2 December 2026. [https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)

<span id="ref-19"></span>\[19\] Anthropic & OpenAI (2026). _Joint statement from Anthropic and OpenAI on recent advances in cryptography_. 5 December 2026. [https://www.anthropic.com/news/joint-statement-cryptography](https://www.anthropic.com/news/joint-statement-cryptography)

_Cover image: the Whirlpool Galaxy (M51) and its companion NGC 5195, from the Hubble Space Telescope. Credit: NASA and ESA, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Messier51_sRGB.jpg). Cropped._
