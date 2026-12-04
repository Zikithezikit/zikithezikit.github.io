"""Numbers for the domain-specific models post. Run: python3 _figures/2026-02-09-domain-specific-language-models/toy.py

Prints the BloombergGPT training arithmetic, the LoRA toy and counts, and the retrieval toy.
Paper figures are quoted from the BloombergGPT, LoRA and RAG papers. The toy inputs are made up.
"""


def n(x, d=0):
    return f"{x:,.{d}f}"


print("## BloombergGPT: steps x batch x sequence")
seq = 2048
warm, rest = 7_200, 139_200 - 7_200
tokens = warm * 1024 * seq + rest * 2048 * seq
print(f"warm-up: {warm:,} steps x 1,024 x {seq:,} = {n(warm * 1024 * seq / 1e9, 1)}B tokens")
print(f"rest: {rest:,} steps x 2,048 x {seq:,} = {n(rest * 2048 * seq / 1e9, 1)}B tokens")
print(f"total = {n(tokens / 1e9, 1)}B (paper: 569B)")
assert round(tokens / 1e9) == 569
seconds = 139_200 * 32.5
print(f"139,200 steps x 32.5 s = {n(seconds)} s = {n(seconds / 86400, 1)} days (paper: about 53)")
gpu_hours = 512 * seconds / 3600
print(f"512 GPUs x {n(seconds / 3600)} h = {n(gpu_hours)} GPU-hours; budget 1.3M -> {n(100 * gpu_hours / 1.3e6)}%")
print(f"tokens per GPU-hour = {n(tokens / gpu_hours)}")

print("\n## LoRA toy: d = k = 4, r = 1")
W0 = [[2, 0, 1, 0], [0, 1, 0, 3], [1, 0, 2, 0], [0, 2, 0, 1]]
B = [1, 0, 2, 0]          # 4 x 1
A = [0, 1, 0, -1]         # 1 x 4
x = [1, 2, 3, 4]
dW = [[b * a for a in A] for b in B]
dot = lambda u, v: sum(p * q for p, q in zip(u, v))
h0 = [dot(row, x) for row in W0]
Ax = dot(A, x)
BAx = [b * Ax for b in B]
print("delta W = B A =", dW)
print("W0 x =", h0, " A x =", Ax, " B (A x) =", BAx, " h =", [p + q for p, q in zip(h0, BAx)])
assert [dot(row, x) for row in dW] == BAx
print(f"parameters: full {4 * 4}, LoRA {1 * (4 + 4)}")

print("\n## LoRA at GPT-3 size: 2 x matrices x d_model x r")
d, layers = 12_288, 96
full = 175_255.8e6
print("| rank r | matrices adapted | trainable parameters | paper | share of 175B | at 2 bytes each |")
print("|---:|---|---:|---:|---:|---:|")
for r, paper in ((1, "4.7M"), (4, "18M"), (8, "37.7M")):
    theta = 2 * (2 * layers) * d * r
    print(f"| {r} | query and value, {layers} layers | {theta:,} | {paper} | {100 * theta / full:.4f}% | {theta * 2 / 1e6:.1f} MB |")
theta4 = 2 * 192 * d * 4
print(f"one matrix: {d:,} x {d:,} = {d * d:,}; rank 4 pair = {2 * d * 4:,}; ratio {d * d / (2 * d * 4):,.0f}")
print(f"full / LoRA r=4 = {full / theta4:,.0f}x (paper: about 10,000x); 350 GB vs {theta4 * 2 / 1e6:.0f} MB")
print(f"100 tasks: full {100 * 350:,} GB, LoRA {350 + 100 * 0.035:.1f} GB")

print("\n## Retrieval toy: word counts and inner products")
VOCAB = ["restart", "database", "rotate", "key", "disk", "full"]
PAGES = {
    "restart-db": "restart the database after a failed restart check the database log",
    "rotate-keys": "rotate the api key every 90 days rotate the signing key too",
    "disk-full": "when the disk is full delete old logs then restart the database",
    "on-call": "who to page when the database is down",
}
QUESTION = "how do I rotate the signing key when the disk is full"
vec = lambda text: [text.split().count(w) for w in VOCAB]
q = vec(QUESTION)
print("| page | " + " | ".join(VOCAB) + " | score |")
print("|---|" + ":-:|" * (len(VOCAB) + 1))
scores = {}
for name, text in PAGES.items():
    v = vec(text)
    scores[name] = dot(v, q)
    print(f"| {name} | " + " | ".join(map(str, v)) + f" | {scores[name]} |")
print(f"| question | " + " | ".join(map(str, q)) + " | |")
top = sorted(scores, key=scores.get, reverse=True)[:2]
print("top 2:", top)
assert top[0] == "rotate-keys"
q2 = vec("the db is out of space")
print("second question 'the db is out of space':", {k: dot(vec(t), q2) for k, t in PAGES.items()})

print("\n## Retrieval at full size")
print(f"RAG paper: 21M passages x 768 numbers x 4 bytes = {21e6 * 768 * 4 / 1e9:.1f} GB")
pages, tok = 5_000, 2_000
chunks = pages * tok // 100
print(f"runbooks: {pages:,} pages x {tok:,} tokens = {pages * tok:,} tokens; in 20 passages a page: {chunks:,} passages")
print(f"index: {chunks:,} x 768 x 4 bytes = {chunks * 768 * 4 / 1e6:.0f} MB; whole pages: {pages * 768 * 4 / 1e6:.1f} MB")
print(f"prompt with top 5 pages: {5 * tok:,} tokens; with top 5 chunks: {5 * 100:,} tokens")
passages = 21_015_324
print(f"embedding time scaled from DPR: {chunks:,} / {passages:,} x 8.8 h x 8 GPUs = {chunks / passages * 8.8 * 8 * 60:.0f} GPU-minutes")
print(f"reading all pages once: {pages * tok:,} tokens = {pages * tok / tokens:.2e} of BloombergGPT's training tokens")
