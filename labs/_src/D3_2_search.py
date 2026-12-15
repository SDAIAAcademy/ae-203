# %% [markdown]
# # Lab 3.2 · Measuring a provided retriever
#
# Day 3 · Session 2 (A provided retriever, measured before use) · 25 min.
#
# The rider assistant of the case organisation, a public transport authority in a fictional city, answers from its
# policy pages, so it needs the right sections in front of the model. The retriever is provided: keyword search (BM25),
# vector search, and the two fused. Before trusting it you measure it on thirty rider questions, twenty in English and
# ten in Arabic, each with the section that answers it. No model call in this lab.
#
# **Reference state.** The 272 section chunks of `transit.chunk_by_section` (one chunk per policy section, with the page
# title in front), the searches `transit.BM25`, `transit.Vectors` and `transit.rrf`, and
# `data/questions/answerable.jsonl`.
#
# **Tasks**
# - [ ] 1 · An evaluation of search: hit at k and MRR (6')
# - [ ] 2 · Three searches, by language (6')
# - [ ] 3 · The misses, and what each points to (7')
# - [ ] 4 · How many passages to hand the model (6')
# - [ ] ✱ Stretch · Weight one ranking more than the other

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-203.git"
    if not Path("/content/llm-applications").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/llm-applications"], check=True)
    os.chdir("/content/llm-applications/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

from collections import Counter

import pandas as pd

import llm
import transit as D

CHUNKS = D.chunk_by_section(D.pages())
QS = D.load_jsonl("questions/answerable.jsonl")
print(len(CHUNKS), "chunks |", len(QS), "questions, e.g.", QS[0])

# %% [markdown]
# ## 1 · An evaluation of search: hit at k and MRR (6')
#
# A search is a function `search(question, k)` that returns `[(score, chunk), ...]`. A question is a hit at k when its
# source section (`source`, such as `P01.1`) is among the top k results. The reciprocal rank is 1 / the rank of the
# first right result (0 if absent); MRR is its mean.
#
# ✏️ **Exercise** · Write `evaluate(search, questions)` that returns a dict with `hit@1`, `hit@5` and `mrr`, rounded to
# two decimals.

# %%
def evaluate(search, questions: list[dict]) -> dict:
    # BEGIN SOLUTION
    h1 = h5 = rr = 0.0
    for q in questions:
        refs = [c["ref"] for _, c in search(q["question"], 5)]
        h1 += refs[:1] == [q["source"]]
        h5 += q["source"] in refs
        rr += 1 / (refs.index(q["source"]) + 1) if q["source"] in refs else 0
    n = len(questions)
    return {"hit@1": round(h1 / n, 2), "hit@5": round(h5 / n, 2), "mrr": round(rr / n, 2)}
    # END SOLUTION


# %%
def first_chunks(question, k):  # a deliberately bad search, to test the evaluation
    return [(0.0, c) for c in CHUNKS[:k]]


try:
    base = evaluate(first_chunks, QS)
except NotImplementedError:
    base = {"hit@1": 0.03, "hit@5": 0.1, "mrr": 0.05}
print("first five chunks, whatever the question:", base)
llm.check(base["hit@5"] < 0.2, "a search that ignores the question scores near zero")

# %% [markdown]
# ## 2 · Three searches, by language (6')
#
# Three searches come with the course, each a function `search(question, k)`:
#
# - **BM25** scores a chunk by the query words it contains: rare words count more, repeats count less and less.
# - **Vectors** compares character 3- to 5-gram profiles, so "refund" also finds "refunded". Learned embeddings from a
#   model do the same with meaning; these run on the laptop with no download.
# - **Hybrid** merges the two rankings with reciprocal rank fusion (RRF): each list adds `1 / (60 + rank)` to a chunk.
#
# ✏️ **Exercise** · Write `by_language(searches)` that returns a DataFrame with one row per search and the columns
# `hit@1`, `hit@5`, `mrr` (all questions), `hit@1 en` and `hit@1 ar`.

# %%
bm25 = D.BM25(CHUNKS).search
vec = D.Vectors(CHUNKS).search
hybrid = lambda q, k=5: D.rrf(bm25(q, 20), vec(q, 20), top=k)
SEARCHES = {"bm25": bm25, "vectors": vec, "hybrid": hybrid}


def by_language(searches: dict) -> pd.DataFrame:
    # BEGIN SOLUTION
    rows = {}
    for name, fn in searches.items():
        row = evaluate(fn, QS)
        for lang in ("en", "ar"):
            row[f"hit@1 {lang}"] = evaluate(fn, [q for q in QS if q["lang"] == lang])["hit@1"]
        rows[name] = row
    return pd.DataFrame(rows).T
    # END SOLUTION


# %%
try:
    TABLE = by_language(SEARCHES)
    print(TABLE.to_string())
    llm.check(TABLE.loc["hybrid", "hit@1"] >= min(TABLE.loc["bm25", "hit@1"], TABLE.loc["vectors", "hit@1"]),
              "the hybrid is at least as good as the weaker of the two")
except NotImplementedError:
    print("evaluate or by_language not written yet")

# %% [markdown]
# 🔍 **Look at** · thirty questions is a small set: one question moves hit@1 by about 0.03 overall and 0.10 in Arabic.
# Differences of one or two questions are noise. AE-304 (retrieval and knowledge engineering) measures searches on
# larger sets and tunes them; here you only need to know whether this one is good enough to answer from.

# %% [markdown]
# ## 3 · The misses, and what each points to (7')
#
# ✏️ **Exercise** · Write `misses(search)` that returns one row per question whose source is not the top result: the
# question's id and language, the source, and the top result's `ref`, `lang` and `status`. Then write `cause(row)`:
# `"superseded page"` if the top result's status is `superseded`, `"other language"` if its language differs from the
# question's, `"same page"` if its ref starts with the same page id as the source (`P03` in `P03.2`), else `"other
# page"`.

# %%
def misses(search) -> pd.DataFrame:
    # BEGIN SOLUTION
    rows = []
    for q in QS:
        top = search(q["question"], 1)[0][1]
        if top["ref"] != q["source"]:
            rows.append({"id": q["id"], "lang": q["lang"], "source": q["source"], "top": top["ref"],
                         "top_lang": top["lang"], "top_status": top["status"], "question": q["question"][:50]})
    return pd.DataFrame(rows)
    # END SOLUTION


def cause(row) -> str:
    # BEGIN SOLUTION
    if row["top_status"] == "superseded":
        return "superseded page"
    if row["top_lang"] != row["lang"]:
        return "other language"
    if row["top"].split(".")[0] == row["source"].split(".")[0]:
        return "same page"
    return "other page"
    # END SOLUTION


# %%
try:
    for name, fn in SEARCHES.items():
        M = misses(fn)
        print(f"{name:8} {len(M)} misses:", dict(Counter(M.apply(cause, axis=1))) if len(M) else "none")
    M = misses(hybrid)
    M["cause"] = M.apply(cause, axis=1)
    print(M.to_string(index=False))
except NotImplementedError:
    print("misses or cause not written yet")

# %% [markdown]
# 🔍 **Look at** · each cause points to a different fix: a superseded page is fixed by filtering on status (the provided
# `transit.Retriever` leaves superseded pages out), another language by a language filter, a section of the same page by
# how the pages are split into chunks. None of them is fixed by a better prompt.

# %% [markdown]
# ## 4 · How many passages to hand the model (6')
#
# More passages raise the chance that the right one is there, and every passage is input tokens on every question.
#
# ✏️ **Exercise** · Write `hit_and_tokens(search, ks)` that returns a DataFrame with one row per k: `hit@k` over all
# questions and `tokens`, the mean of the summed `llm.count_tokens` of the top-k chunks' text.

# %%
def hit_and_tokens(search, ks=(1, 2, 4, 8)) -> pd.DataFrame:
    # BEGIN SOLUTION
    rows = []
    for k in ks:
        hit = tokens = 0
        for q in QS:
            found = search(q["question"], k)
            hit += q["source"] in [c["ref"] for _, c in found]
            tokens += sum(llm.count_tokens(c["text"]) for _, c in found)
        rows.append({"k": k, "hit@k": round(hit / len(QS), 2), "tokens": round(tokens / len(QS))})
    return pd.DataFrame(rows).set_index("k")
    # END SOLUTION


# %%
try:
    K = hit_and_tokens(hybrid)
    print(K.to_string())
    llm.check(K["tokens"].is_monotonic_increasing, "each extra passage costs tokens on every question")
except NotImplementedError:
    print("hit_and_tokens not written yet")

# %% [markdown]
# 🔍 **Look at** · where the hit rate stops rising. Lab 3.3 hands the model four passages from `transit.Retriever`: past
# that point, more passages mostly add tokens, and give the model more text that does not answer the question.

# %% [markdown]
# ## ✱ Stretch · Weight one ranking more than the other

# %%
def stretch():
    # BEGIN SOLUTION
    for w in (0.5, 1.0, 2.0):
        def weighted(q, k=5, w=w):
            score, keep = Counter(), {}
            for weight, ranking in ((w, bm25(q, 20)), (1.0, vec(q, 20))):
                for rank, (_, c) in enumerate(ranking, 1):
                    score[c["chunk"]] += weight / (60 + rank)
                    keep[c["chunk"]] = c
            return [(s, keep[cid]) for cid, s in score.most_common(k)]
        print("BM25 weight", w, evaluate(weighted, QS))
    # END SOLUTION


try:
    stretch()
except NotImplementedError:
    print("✱ stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why measure on questions with known source sections before answering from a search?
# <details><summary>Answer</summary>Without them, "it looks right" is the only measure; with them, a change of search,
# chunking or k has a number.</details>
#
# 2. Keyword search misses "refunded" for "refund". Which of the three searches catches it, and why?
# <details><summary>Answer</summary>The character n-gram vectors, which share most of their pieces; learned
# embeddings would too.</details>
#
# 3. The top result for a question is the superseded refund page. Is the fix in the prompt or in the search?
# <details><summary>Answer</summary>In the search: filter on the page's status before ranking, so the old page cannot
# be handed to the model at all.</details>
#
# **Carry forward.** `transit.Retriever` is this hybrid over the current section chunks; Lab 3.3 hands its passages to
# the model.
