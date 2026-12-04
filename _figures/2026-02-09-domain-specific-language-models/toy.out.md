## BloombergGPT: steps x batch x sequence
warm-up: 7,200 steps x 1,024 x 2,048 = 15.1B tokens
rest: 132,000 steps x 2,048 x 2,048 = 553.6B tokens
total = 568.7B (paper: 569B)
139,200 steps x 32.5 s = 4,524,000 s = 52.4 days (paper: about 53)
512 GPUs x 1,257 h = 643,413 GPU-hours; budget 1.3M -> 49%
tokens per GPU-hour = 883,954

## LoRA toy: d = k = 4, r = 1
delta W = B A = [[0, 1, 0, -1], [0, 0, 0, 0], [0, 2, 0, -2], [0, 0, 0, 0]]
W0 x = [5, 14, 7, 8]  A x = -2  B (A x) = [-2, 0, -4, 0]  h = [3, 14, 3, 8]
parameters: full 16, LoRA 8

## LoRA at GPT-3 size: 2 x matrices x d_model x r
| rank r | matrices adapted | trainable parameters | paper | share of 175B | at 2 bytes each |
|---:|---|---:|---:|---:|---:|
| 1 | query and value, 96 layers | 4,718,592 | 4.7M | 0.0027% | 9.4 MB |
| 4 | query and value, 96 layers | 18,874,368 | 18M | 0.0108% | 37.7 MB |
| 8 | query and value, 96 layers | 37,748,736 | 37.7M | 0.0215% | 75.5 MB |
one matrix: 12,288 x 12,288 = 150,994,944; rank 4 pair = 98,304; ratio 1,536
full / LoRA r=4 = 9,285x (paper: about 10,000x); 350 GB vs 38 MB
100 tasks: full 35,000 GB, LoRA 353.5 GB

## Retrieval toy: word counts and inner products
| page | restart | database | rotate | key | disk | full | score |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| restart-db | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| rotate-keys | 0 | 0 | 2 | 2 | 0 | 0 | 4 |
| disk-full | 1 | 1 | 0 | 0 | 1 | 1 | 2 |
| on-call | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| question | 0 | 0 | 1 | 1 | 1 | 1 | |
top 2: ['rotate-keys', 'disk-full']
second question 'the db is out of space': {'restart-db': 0, 'rotate-keys': 0, 'disk-full': 0, 'on-call': 0}

## Retrieval at full size
RAG paper: 21M passages x 768 numbers x 4 bytes = 64.5 GB
runbooks: 5,000 pages x 2,000 tokens = 10,000,000 tokens; in 20 passages a page: 100,000 passages
index: 100,000 x 768 x 4 bytes = 307 MB; whole pages: 15.4 MB
prompt with top 5 pages: 10,000 tokens; with top 5 chunks: 500 tokens
embedding time scaled from DPR: 100,000 / 21,015,324 x 8.8 h x 8 GPUs = 20 GPU-minutes
reading all pages once: 10,000,000 tokens = 1.76e-05 of BloombergGPT's training tokens
