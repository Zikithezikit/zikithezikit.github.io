---
title: "Domain-Specific Language Models: Four Ways to Build One"
author: yoav
description: "A domain-specific language model is a general model adapted to one field, by training from scratch, continuing pretraining, fine-tuning or retrieval. What each costs, with numbers from BloombergGPT, Code Llama and Med-PaLM, and LoRA and retrieval worked by hand."
date: 2026-02-09 12:00:00 +0200
lang: en
categories: [machine-learning, language-models]
tags: [domain-specific-models, language-models, fine-tuning, continued-pretraining, retrieval-augmented-generation, llm]
pin: false
math: true
mermaid: false
media_subpath: /assets/images/2026-02-09-domain-specific-language-models/
image:
  path: cover.jpg
  alt: "Comic-book drawing of the Batcomputer in the Batcave, labelled as the world's most powerful computer system"
---

## 01. The question

A general language model is trained on text from everywhere. A bank, a hospital or a software team has one field and its own documents. The question is how to get a model that works well in that field.

The answer has a name: a domain-specific language model (DSLM). It is a language model whose training or inputs were chosen to fit one field. Published examples:

- BloombergGPT, for finance. 50 billion parameters, trained on financial and general text [\[1\]](#ref-1).
- Med-PaLM, for medical questions. Built by adapting an existing 540-billion-parameter model [\[2\]](#ref-2).
- Code Llama, for programming. Built from Llama 2 [\[3\]](#ref-3).

There is no single recipe. The three models above were built in three different ways.

> Every number comes from a cited paper, or is marked "made up for the example". Scores are the authors' own and are not comparable across papers.
{: .prompt-info }

## 02. What are the four ways?

Each way changes a different thing.

- **Pretraining from scratch.** Start from random weights and train on a corpus that includes a large amount of domain text. BloombergGPT mixed financial and general text [\[1, p. 4\]](#ref-1).
- **Continued pretraining.** Start from a trained general model and keep training it on domain text, with the same next-word objective. Gururangan et al. call this domain-adaptive pretraining and tested it on four domains [\[4\]](#ref-4). Code Llama does this with code [\[3, p. 3\]](#ref-3).
- **Fine-tuning.** Start from a trained model and train it on a small set of examples of the task. Med-PaLM did this with a method called instruction prompt tuning [\[2\]](#ref-2). Low-rank adaptation (LoRA) freezes the original weights and trains small added matrices, so only a fraction of the parameters change [\[5\]](#ref-5).
- **Retrieval.** Do not change the model. At question time, fetch passages from a document store and give them to the model. Lewis et al. call the weights the parametric memory and the document store the non-parametric memory [\[6\]](#ref-6).

The first three change the weights. The fourth changes what the model sees.

## 03. What does training from scratch cost?

BloombergGPT is the clearest published case. The abstract gives two corpus sizes [\[1, p. 1\]](#ref-1):

- 363 billion tokens of financial data, built from Bloomberg's archives.
- 345 billion tokens from general datasets.

Those add up to 708 billion. The training text counts 709 billion tokens available, which I take to be rounding. The paper reports the financial part as 51.27% of training [\[1, p. 7\]](#ref-1).

The model did not read all of it. Training stopped after 139,200 steps, about 53 days, at 569 billion tokens out of the 709 billion available [\[1, p. 16\]](#ref-1). That is 569 / 709 = 0.80 of one pass over the data, which matches the paper's "about 80% of one epoch".

The token count can be rebuilt from three numbers in the paper. Each training sequence is 2,048 tokens. The first 7,200 steps used a batch of 1,024 sequences, and the rest used 2,048 [\[1, sec. 3.3\]](#ref-1).

| Phase | Steps | Sequences per step | Tokens |
|---|---:|---:|---:|
| Warm-up | 7,200 | 1,024 | 15.1 billion |
| Rest | 132,000 | 2,048 | 553.6 billion |
| Total | 139,200 | | 568.7 billion |

_My multiplication: steps × sequences × 2,048 tokens. The paper reports 569 billion._

The time works the same way. One step took 32.5 seconds on 512 A100 GPUs with 40 GB each [\[1, table 4\]](#ref-1). 139,200 × 32.5 s is 4,524,000 s, which is 52.4 days. Across 512 GPUs that is 643,413 GPU-hours. The team had budgeted 1.3 million GPU-hours and kept part of it as a buffer for failures and restarts [\[1, sec. 3.2\]](#ref-1). The GPU-hours are my calculation. The paper does not print them.

The paper's claim is that the mix gives a model that outperforms existing models on financial tasks, and is on par or better on general benchmarks [\[1, p. 4\]](#ref-1). The authors also say they built what they call the largest domain-specific dataset yet [\[1, p. 4\]](#ref-1).

The corpus is hundreds of billions of tokens, and the paper says Bloomberg's analysts had collected financial documents over forty years [\[1, p. 4\]](#ref-1). Most teams do not have a corpus like that.

## 04. What does continued pretraining cost?

Code Llama starts from Llama 2 weights and trains on a code-heavy dataset. The 7B, 13B and 34B models saw 500 billion tokens. The 70B model saw 1 trillion [\[3, p. 3\]](#ref-3).

Llama 2 was trained on 2 trillion tokens [\[3, p. 7\]](#ref-3). So the extra training for the smaller models is 500 / 2,000 = 25% of the original token count.

The 500 billion tokens are mostly code, with some natural language around it [\[3, p. 5\]](#ref-3):

| Part of the dataset | Share |
|---|---:|
| Code | 85% |
| Natural language related to code | 8% |
| Natural language | 7% |

_Dataset mix for Code Llama at 500 billion tokens [\[3, p. 5\]](#ref-3)._

The authors report two results from this. Starting from Llama 2 beats the same architecture trained on code only, for the same budget [\[3, p. 1\]](#ref-3). And Llama 2 70B is roughly equivalent to Code Llama 7B on Python coding benchmarks [\[3, p. 7\]](#ref-3). The 70B model is 10 times the size of the 7B one.

## 05. What does fine-tuning change?

Fine-tuning trains on a set of task examples, not on a full corpus.

Med-PaLM is the example. The authors tested the 540-billion-parameter PaLM and its instruction-tuned version Flan-PaLM on a set of medical question benchmarks [\[2\]](#ref-2):

- Flan-PaLM scored 67.6% on MedQA, which uses US medical licensing exam questions. The authors say that beats the previous best by over 17%.
- Instruction prompt tuning of Flan-PaLM produced Med-PaLM.
- Human raters scored answers on factuality, precision, possible harm and bias. They found key gaps in Flan-PaLM's answers. The authors say Med-PaLM performs encouragingly but remains inferior to clinicians.

So a tuned model can score well on exam questions and still fall short of a clinician. The same paper reports that comprehension, recall and reasoning improved with model size and with tuning.

LoRA lowers the price of fine-tuning. For GPT-3 175B, the LoRA authors report 10,000 times fewer trainable parameters and 3 times less GPU memory than full fine-tuning with Adam [\[5\]](#ref-5).

## 06. LoRA, small enough to do by hand

LoRA freezes a weight matrix $$\mathbf{W}_0$$ and learns its change as the product of two thin matrices, $$\Delta\mathbf{W} = \mathbf{B}\mathbf{A}$$. For a matrix of $$d \times k$$ numbers, $$\mathbf{B}$$ is $$d \times r$$ and $$\mathbf{A}$$ is $$r \times k$$. The rank $$r$$ is much smaller than $$d$$ and $$k$$. The layer computes $$\mathbf{h} = \mathbf{W}_0\mathbf{x} + \mathbf{B}\mathbf{A}\mathbf{x}$$ [\[5, sec. 4.1\]](#ref-5).

GPT-3 has $$d = k = 12{,}288$$ [\[5, sec. 1\]](#ref-5). Here $$d = k = 4$$ and $$r = 1$$. The mechanics are identical. Every number in the toy is made up.

$$
\mathbf{W}_0 = \begin{bmatrix} 2 & 0 & 1 & 0 \\ 0 & 1 & 0 & 3 \\ 1 & 0 & 2 & 0 \\ 0 & 2 & 0 & 1 \end{bmatrix},\quad
\mathbf{B} = \begin{bmatrix} 1 \\ 0 \\ 2 \\ 0 \end{bmatrix},\quad
\mathbf{A} = \begin{bmatrix} 0 & 1 & 0 & -1 \end{bmatrix},\quad
\mathbf{x} = \begin{bmatrix} 1 \\ 2 \\ 3 \\ 4 \end{bmatrix}
$$

The frozen part is one ordinary matrix product:

$$
\mathbf{W}_0\mathbf{x} = \begin{bmatrix} 2 + 3 \\ 2 + 12 \\ 1 + 6 \\ 4 + 4 \end{bmatrix} = \begin{bmatrix} 5 \\ 14 \\ 7 \\ 8 \end{bmatrix}
$$

The trained part takes two cheap steps. First $$\mathbf{A}\mathbf{x} = 2 - 4 = -2$$, a single number. Then $$\mathbf{B}$$ spreads it over the outputs:

$$
\mathbf{B}(\mathbf{A}\mathbf{x}) = \begin{bmatrix} -2 \\ 0 \\ -4 \\ 0 \end{bmatrix},\qquad
\mathbf{h} = \begin{bmatrix} 5 \\ 14 \\ 7 \\ 8 \end{bmatrix} + \begin{bmatrix} -2 \\ 0 \\ -4 \\ 0 \end{bmatrix} = \begin{bmatrix} 3 \\ 14 \\ 3 \\ 8 \end{bmatrix}
$$

Multiplied out, the update is a full 4 by 4 matrix:

$$
\Delta\mathbf{W} = \mathbf{B}\mathbf{A} = \begin{bmatrix} 0 & 1 & 0 & -1 \\ 0 & 0 & 0 & 0 \\ 0 & 2 & 0 & -2 \\ 0 & 0 & 0 & 0 \end{bmatrix}
$$

Every row is a multiple of $$\mathbf{A}$$. That is what rank 1 means. $$\mathbf{W}_0$$ holds 16 numbers. $$\mathbf{B}$$ and $$\mathbf{A}$$ together hold 4 + 4 = 8. In general the count is $$dk$$ against $$r(d + k)$$.

At 4 by 4 the saving is a factor of 2. One GPT-3 attention matrix is 12,288 × 12,288 = 150,994,944 numbers. A rank 4 pair for it is 2 × 12,288 × 4 = 98,304 numbers, which is 1,536 times fewer.

The paper adapts the query and value matrices in all 96 layers, 192 matrices in all, and counts the trainable parameters as 2 × matrices × $$d$$ × $$r$$ [\[5, sec. 5.1\]](#ref-5):

| Rank $$r$$ | Trainable parameters | In the paper | Share of GPT-3 | At 2 bytes each |
|---:|---:|---:|---:|---:|
| 1 | 4,718,592 | 4.7M | 0.0027% | 9.4 MB |
| 4 | 18,874,368 | 18M | 0.0108% | 37.7 MB |
| 8 | 37,748,736 | 37.7M | 0.0215% | 75.5 MB |

_My multiplication from the paper's formula. The paper's figures are from its table 4 and section 7.1 [\[5\]](#ref-5). Table 4 does not print the rank. The formula gives its two figures at ranks 1 and 8. GPT-3 with full fine-tuning has 175,255.8 million trainable parameters._

The rank 4 row is the paper's headline. 175,255.8 million divided by 18.9 million is 9,285, which the paper rounds to 10,000 times. At 2 bytes a number the adapter is 37.7 MB. The paper says roughly 35 MB, against 350 GB for the full model [\[5, sec. 4.2\]](#ref-5). A team with 100 fine-tuned tasks stores 350 GB + 100 × 35 MB, about 354 GB, and not 100 × 350 GB [\[5, sec. 4.2\]](#ref-5).

A low rank was enough on the paper's GPT-3 tasks. With query and value adapted, rank 1 scored 73.4% on WikiSQL and rank 64 scored 73.5%. The authors say they do not expect a small rank to work for every task [\[5, sec. 7.2\]](#ref-5).

## 07. What does retrieval change?

Retrieval leaves the weights alone. The document store can be read and updated without retraining [\[6\]](#ref-6). That fits knowledge that changes, such as prices, policies and manuals.

In the original paper, the store is a dense vector index of Wikipedia and the model is a pretrained sequence-to-sequence model. Wikipedia is cut into passages of 100 words, 21 million of them. For each question the retriever fetches the top 5 or 10 passages, and they are concatenated with the question as the generator's input [\[6, sec. 2.3, sec. 3\]](#ref-6). On three open-domain question answering tasks it beat parametric-only models. Its generated text was more specific, more diverse and more factual than a parametric-only baseline [\[6\]](#ref-6).

Retrieval has limits that follow from how it works. If the right passage is not fetched, the model has nothing to use. And a passage can only give facts. It does not teach the model the field's vocabulary or its way of reasoning. This is my reasoning, not a result from the paper.

## 08. Retrieval, small enough to do by hand

The retriever turns every passage and every question into a vector of $$d$$ numbers. The score of a passage is the inner product of its vector with the question's vector, and the passages with the highest scores are fetched [\[6, sec. 2.2\]](#ref-6) [\[7, sec. 3.1\]](#ref-7).

The real retriever gets its vectors from a trained BERT network, with $$d = 768$$ [\[7, sec. 3.1\]](#ref-7). Here $$d = 6$$ and each number is a word count. The scoring is identical. The vectors are a simplification, and it has a cost that shows up below. The four pages are made up:

| Page | Text |
|---|---|
| restart-db | restart the database after a failed restart check the database log |
| rotate-keys | rotate the api key every 90 days rotate the signing key too |
| disk-full | when the disk is full delete old logs then restart the database |
| on-call | who to page when the database is down |

The question is "how do I rotate the signing key when the disk is full". Count six words in each text:

| | restart | database | rotate | key | disk | full | Score |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| restart-db | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| rotate-keys | 0 | 0 | 2 | 2 | 0 | 0 | 4 |
| disk-full | 1 | 1 | 0 | 0 | 1 | 1 | 2 |
| on-call | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| the question | 0 | 0 | 1 | 1 | 1 | 1 | |

_Computed with `toy.py`. The score is the row times the question row, entry by entry, added up._

For rotate-keys the score is $$2 \cdot 1 + 2 \cdot 1 = 4$$. For disk-full it is $$1 \cdot 1 + 1 \cdot 1 = 2$$. With the top 2 fetched, the model gets rotate-keys and disk-full in its prompt and never sees the other two pages.

Now ask "the db is out of space". None of the six words appears in it. The question vector is all zeros and every page scores 0. The disk-full page is the right one, and word counts cannot find it. A trained encoder is there to put "out of space" near "disk is full". The retriever in the paper was trained on question and answer pairs for that purpose [\[6, sec. 2.2\]](#ref-6).

At full size the same table has 21,015,324 rows of 768 numbers [\[7, sec. 4.1\]](#ref-7). At 4 bytes a number that is 64.5 GB before any compression. Computing those vectors took about 8.8 hours on 8 GPUs, and building the search index took another 8.5 hours on one server [\[7, sec. 5.4\]](#ref-7). The 64.5 GB is my multiplication.

## 09. How do the four compare?

| | Changes the weights | What you need | Updating knowledge | Reported anchor |
|---|---|---|---|---|
| From scratch | Yes, all | A corpus of hundreds of billions of tokens | Retrain | 569B tokens, about 53 days [\[1, p. 16\]](#ref-1) |
| Continued pretraining | Yes, all | Billions of domain tokens | Continue training | 500B tokens on top of 2T [\[3, p. 3\]](#ref-3) |
| Fine-tuning | Yes, or a small part with LoRA | Labelled examples of the task | Tune again | 3 times less memory with LoRA [\[5\]](#ref-5) |
| Retrieval | No | A searchable document store | Edit the store | No retraining [\[6\]](#ref-6) |

_The first three columns are my summary of the papers. The last column quotes them. The "what you need" column is my reading, not a threshold any paper states._

The methods can be combined. BloombergGPT's paper contrasts its approach with models trained only on domain data and with models that adapt a very large general model, and cites Med-PaLM as one of the second kind [\[1, p. 4\]](#ref-1). Retrieval can sit on top of any of them.

## 10. Which one to pick?

Here is one decision, worked through. Everything in it is made up.

A support team has 5,000 runbook pages. Each page averages 2,000 tokens. The pages change every week. The team wants answers that point to the page they came from.

The corpus is 5,000 × 2,000 = 10,000,000 tokens. BloombergGPT's financial data alone is 363 billion tokens [\[1, p. 1\]](#ref-1). That is 363,000,000,000 / 10,000,000 = 36,300 times more. Training from scratch is out, and so is continued pretraining on a corpus this small. I assume 10 million tokens is too little for it, based on the sizes in sections 03 and 04. No paper gives a minimum.

![Bars of token counts on a log scale: Llama 2 pretraining 2 trillion, Code Llama 70B 1 trillion on top, BloombergGPT 709 billion available and 569 billion trained on, Code Llama 7B to 34B 500 billion on top, and the made-up 5,000 runbook pages 10 million](tokens.png){: w="1200" h="735" .shadow }
_Token counts from the BloombergGPT and Code Llama papers. The runbook bar is made up._

The steps:

1. The answers live in pages that change weekly, and the team wants citations. Start with retrieval. Editing a page updates the system, with no retraining [\[6\]](#ref-6).
2. Test on real questions with the right page already in the prompt. If the answers are right, stop here.
3. If they are wrong in a systematic way, such as a wrong output format or a misused term, collect examples of good answers and fine-tune, with LoRA if memory is the limit [\[5\]](#ref-5).
4. Whatever the choice, have a person who knows the field review a sample of answers. Flan-PaLM scored well on exam questions and still showed gaps under human review [\[2\]](#ref-2).

Step 1 can be sized with the numbers of section 08. Split each page into 20 passages. That number is made up.

| Quantity | Value | From |
|---|---:|---|
| Passages | 100,000 | 5,000 pages × 20 |
| Index, uncompressed | 307 MB | 100,000 × 768 × 4 bytes |
| Computing the vectors | about 20 GPU-minutes | 0.48% of 8.8 hours × 8 GPUs |
| Prompt with the top 5 passages | 500 tokens | 5 × 100 tokens |
| Prompt with the top 5 whole pages | 10,000 tokens | 5 × 2,000 tokens |

_My arithmetic. It assumes the same encoder and hardware as the DPR paper, and passages of 100 tokens. 0.48% is 100,000 of the paper's 21,015,324 passages, and the 8.8 hours on 8 GPUs are from [\[7, sec. 5.4\]](#ref-7)._

The whole store fits in the memory of a laptop. When a page changes, its 20 vectors are computed again and the other 99,980 stay as they are.

> The sizes in this example are made up. Replace them with your own page count and token count before comparing.
{: .prompt-warning }

## 11. Try it

Plain Python, no packages. It recounts the LoRA parameters of section 06 and scores the four pages of section 08.

```python
def lora(d_model, matrices, r):            # trainable numbers: 2 x matrices x d_model x r
    return 2 * matrices * d_model * r

print(lora(12_288, 2 * 96, 4))             # 18874368, GPT-3 with query and value adapted
print(round(175_255.8e6 / lora(12_288, 2 * 96, 4)))   # 9285 times fewer than full fine-tuning

words = ["restart", "database", "rotate", "key", "disk", "full"]
pages = {
    "restart-db": "restart the database after a failed restart check the database log",
    "rotate-keys": "rotate the api key every 90 days rotate the signing key too",
    "disk-full": "when the disk is full delete old logs then restart the database",
    "on-call": "who to page when the database is down",
}

def vector(text):                          # one count per word in the list
    return [text.split().count(w) for w in words]

def score(question, page):                 # inner product, as in the RAG retriever
    return sum(q * p for q, p in zip(vector(question), vector(page)))

for q in ("how do I rotate the signing key when the disk is full", "the db is out of space"):
    print({name: score(q, text) for name, text in pages.items()})
```

Output:

```text
18874368
9285
{'restart-db': 0, 'rotate-keys': 4, 'disk-full': 2, 'on-call': 0}
{'restart-db': 0, 'rotate-keys': 0, 'disk-full': 0, 'on-call': 0}
```

Put your own pages and questions in. The second line of scores is the case to look for: a question whose right page scores 0.

## Sources

<span id="ref-1"></span>\[1\] Wu, S., Irsoy, O., Lu, S., Dabravolski, V., Dredze, M., Gehrmann, S., Kambadur, P., Rosenberg, D., & Mann, G. (2023). _BloombergGPT: A large language model for finance_. arXiv:2303.17564. [https://arxiv.org/abs/2303.17564](https://arxiv.org/abs/2303.17564)

<span id="ref-2"></span>\[2\] Singhal, K., Azizi, S., et al. (2022). _Large language models encode clinical knowledge_. arXiv:2212.13138. [https://arxiv.org/abs/2212.13138](https://arxiv.org/abs/2212.13138)

<span id="ref-3"></span>\[3\] Rozière, B., Gehring, J., Gloeckle, F., Sootla, S., et al. (2023). _Code Llama: Open foundation models for code_. arXiv:2308.12950. [https://arxiv.org/abs/2308.12950](https://arxiv.org/abs/2308.12950)

<span id="ref-4"></span>\[4\] Gururangan, S., Marasović, A., Swayamdipta, S., Lo, K., Beltagy, I., Downey, D., & Smith, N. A. (2020). _Don't stop pretraining: Adapt language models to domains and tasks_. ACL 2020. arXiv:2004.10964. [https://arxiv.org/abs/2004.10964](https://arxiv.org/abs/2004.10964)

<span id="ref-5"></span>\[5\] Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., & Chen, W. (2021). _LoRA: Low-rank adaptation of large language models_. arXiv:2106.09685. [https://arxiv.org/abs/2106.09685](https://arxiv.org/abs/2106.09685)

<span id="ref-6"></span>\[6\] Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). _Retrieval-augmented generation for knowledge-intensive NLP tasks_. NeurIPS 2020. arXiv:2005.11401. [https://arxiv.org/abs/2005.11401](https://arxiv.org/abs/2005.11401)

<span id="ref-7"></span>\[7\] Karpukhin, V., Oğuz, B., Min, S., Lewis, P., Wu, L., Edunov, S., Chen, D., & Yih, W. (2020). _Dense passage retrieval for open-domain question answering_. EMNLP 2020. arXiv:2004.04906. [https://arxiv.org/abs/2004.04906](https://arxiv.org/abs/2004.04906)
