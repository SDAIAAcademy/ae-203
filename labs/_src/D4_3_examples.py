# %% [markdown]
# # Lab 4.3 · Examples in the prompt, chosen with the evaluation set
#
# Day 4 · Session 3 (Examples in the prompt, chosen with the evaluation set) · 25 min.
#
# The contact centre of the case organisation, a public transport authority in a fictional city, sends each complaint to
# one of six desks, and the rider assistant proposes the desk. A message at the wrong desk waits a day longer. You score
# the instructions alone on a 36-message evaluation set, then random examples, a set you design, and two sets that go
# wrong, and you record which prompt variant to keep and why.
#
# **Reference state.** `data/messages.jsonl` with gold labels, and the transport authority's desk rule `desk_of` below.
# Files you write go to `artifacts/lab43/`.
#
# **Tasks**
# - [ ] 1 · Score a prompt variant: accuracy, parse rate, tokens (6')
# - [ ] 2 · Random examples, and what they miss (5')
# - [ ] 3 · Design the examples (7')
# - [ ] 4 · Two sets that go wrong (4')
# - [ ] 5 · Record the choice (3')
# - [ ] ✱ Stretch · State the exception in the instructions too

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

import json
import random
from collections import Counter

import pandas as pd

import llm
import transit as D

OUT = Path("artifacts/lab43")
OUT.mkdir(parents=True, exist_ok=True)

DESKS = {"OPS": "trip operations: delays and cancellations", "FARES": "fares and charges",
         "FOUND": "lost and found property", "ACCESS": "lifts, ramps and assistance",
         "CONDUCT": "staff behaviour and cleanliness", "GENERAL": "anything else"}
BY_TYPE = {"delay": "OPS", "cancellation": "OPS", "overcharge": "FARES", "lost_item": "FOUND",
           "accessibility": "ACCESS", "staff": "CONDUCT", "cleanliness": "CONDUCT", "other": "GENERAL"}


def desk_of(gold: dict) -> str:
    """The transport authority's rule. One exception the desk names do not tell: any request for money back goes
    to FARES."""
    return "FARES" if gold["refund_requested"] else BY_TYPE[gold["complaint_type"]]


SYSTEM = ("You route rider complaints for the transport authority to one desk.\nDesks:\n"
          + "\n".join(f"- {code}: {text}" for code, text in DESKS.items())
          + '\nReply with JSON: {"desk": "<code>"} and nothing else.')

MSGS = D.messages()
for m in MSGS:
    m["desk"] = desk_of(m["gold"])

# The evaluation set: 6 messages per desk (3 in quick mode), fixed by a seed. Two of each six FARES messages are
# requests for money back after a delay, and two after a cancellation: the exception the desk names do not tell.
PER_DESK = llm.pick(6, 3)
rng = random.Random(203)
EVAL = []
for code in DESKS:
    if code == "FARES":
        for kind, n in (("delay", PER_DESK // 3), ("cancellation", PER_DESK // 3), ("overcharge", PER_DESK - 2 * (PER_DESK // 3))):
            EVAL += rng.sample([m for m in MSGS if m["desk"] == "FARES" and m["gold"]["complaint_type"] == kind], n)
    else:
        EVAL += rng.sample([m for m in MSGS if m["desk"] == code], PER_DESK)
EVAL_IDS = {m["id"] for m in EVAL}
POOL = [m for m in MSGS if m["id"] not in EVAL_IDS]  # examples come from here, never from the evaluation set
print(len(EVAL), "evaluation messages:", dict(Counter(m["desk"] for m in EVAL)), "|", dict(Counter(m["lang"] for m in EVAL)))
print(len(POOL), "messages to choose examples from |", llm.describe())


def route(text: str, examples: list[dict] = (), system: str = SYSTEM) -> tuple[str, int]:
    """The assistant's proposed desk for one message: (reply text, input tokens). Each example is a rider message and
    the reply it should get, sent as a user and an assistant turn before the real message."""
    messages = [{"role": "system", "content": system}]
    for e in examples:
        messages += [{"role": "user", "content": e["text"]},
                     {"role": "assistant", "content": e.get("reply") or json.dumps({"desk": e["desk"]})}]
    resp = llm.complete(messages + [{"role": "user", "content": text}])
    return llm.text(resp), resp.usage.prompt_tokens


# %% [markdown]
# ## 1 · Score a prompt variant: accuracy, parse rate, tokens (6')
#
# ✏️ **Exercise** · Write `parse(reply)`: the desk code if the reply is a JSON object `{"desk": CODE}` with one of the
# six codes exactly as written, else `None`. Then write `score(examples, system=SYSTEM)` that routes every evaluation
# message and returns a dict: `accuracy` (share routed to the right desk), `parsed` (share that parsed), and
# `tokens` (mean input tokens per call), the first two rounded to two decimals.

# %%
def parse(reply: str) -> str | None:
    # BEGIN SOLUTION
    try:
        value = json.loads(reply)
    except json.JSONDecodeError:
        return None
    desk = value.get("desk") if isinstance(value, dict) else None
    return desk if desk in DESKS else None
    # END SOLUTION


def score(examples: list[dict] = (), system: str = SYSTEM) -> dict:
    # BEGIN SOLUTION
    right = parsed = tokens = 0
    for m in EVAL:
        reply, used = route(m["text"], examples, system)
        desk = parse(reply)
        parsed += desk is not None
        right += desk == m["desk"]
        tokens += used
    n = len(EVAL)
    return {"accuracy": round(right / n, 2), "parsed": round(parsed / n, 2), "tokens": round(tokens / n)}
    # END SOLUTION


# %%
RESULTS = {}
try:
    RESULTS["no examples"] = score()
    print(RESULTS["no examples"])
    print("one reply that did not parse:", next(r for r in (route(m["text"])[0] for m in EVAL) if parse(r) is None))
    llm.check(RESULTS["no examples"]["parsed"] < 1, "without examples some replies come back in another shape")
except NotImplementedError:
    print("score not written yet")

# %% [markdown]
# ## 2 · Random examples, and what they miss (5')
#
# ✏️ **Exercise** · Write `misses(examples)`: the list of what a set of examples does not show, as strings: each desk
# with no example (`"no OPS"`), and `"no money-back exception"` when no example is a delay or a cancellation routed
# to FARES.

# %%
def misses(examples: list[dict]) -> list[str]:
    # BEGIN SOLUTION
    shown = {e["desk"] for e in examples}
    out = [f"no {code}" for code in DESKS if code not in shown]
    if not any(e["desk"] == "FARES" and e["gold"]["complaint_type"] in ("delay", "cancellation") for e in examples):
        out.append("no money-back exception")
    return out
    # END SOLUTION


# %%
for seed in (1, 2, 3):
    draw = random.Random(seed).sample(POOL, 6)
    try:
        RESULTS[f"random 6, seed {seed}"] = s = score(draw)
        print(f"seed {seed}: {s} | misses: {misses(draw)}")
    except NotImplementedError:
        print("score or misses not written yet")
        break

# %% [markdown]
# 🔍 **Look at** · the spread between the three draws is the luck of the draw, not a property of the model. A draw
# that misses the money-back exception sends those requests to OPS, as the desk names suggest. A draw whose only delay
# is a money-back one does the opposite: it sends every delay to FARES. An exception needs its ordinary case next to
# it.

# %% [markdown]
# ## 3 · Design the examples (7')
#
# ✏️ **Exercise** · Write `design(pool)` that returns 9 examples from the pool: one per desk, each with no request for
# money back; two money-back exceptions (a delay and a cancellation, routed to FARES); and the ordinary case of the
# second exception, a cancellation with no request for money back, routed to OPS. The OPS example of the first six is a
# delay, the ordinary case of the first exception. Use at least one message in English, one in Arabic and one in
# Arabizi, and end with an example whose desk is not FARES, so the last example does not repeat the desk most examples
# share.

# %%
def design(pool: list[dict]) -> list[dict]:
    # BEGIN SOLUTION
    langs = ["en", "ar", "arabizi", "en", "ar", "arabizi"]
    picked = []
    for code, lang in zip(DESKS, langs):
        picked.append(next(m for m in pool if m["desk"] == code and not m["gold"]["refund_requested"]
                           and (code != "OPS" or m["gold"]["complaint_type"] == "delay") and m["lang"] == lang))
    ordinary = next(m for m in pool if m["desk"] == "OPS" and m["gold"]["complaint_type"] == "cancellation"
                    and m["lang"] == "ar")
    exceptions = [next(m for m in pool if m["desk"] == "FARES" and m["gold"]["complaint_type"] == t and m["lang"] == l)
                  for t, l in (("delay", "en"), ("cancellation", "ar"))]
    return exceptions + [ordinary] + picked  # the last example is GENERAL
    # END SOLUTION


# %%
try:
    DESIGNED = design(POOL)
    print([(e["desk"], e["gold"]["complaint_type"], e["lang"]) for e in DESIGNED])
    llm.check(not {e["id"] for e in DESIGNED} & EVAL_IDS and misses(DESIGNED) == [],
              "no example is in the evaluation set, and nothing is missing")
    llm.check({"delay", "cancellation"} <= {e["gold"]["complaint_type"] for e in DESIGNED if e["desk"] == "OPS"},
              "each exception has its ordinary case beside it")
    RESULTS["designed 9"] = score(DESIGNED)
    print(RESULTS["designed 9"])
except NotImplementedError:
    DESIGNED = []
    print("design not written yet")

# %% [markdown]
# ## 4 · Two sets that go wrong (4')
#
# Before running, predict each score. **Unbalanced:** six of eight examples from OPS. **Prose last:** the designed set,
# with the last reply written as a sentence instead of JSON.

# %%
unbalanced = [m for m in POOL if m["desk"] == "OPS"][:6] + [next(m for m in POOL if m["desk"] == c) for c in ("FOUND", "FARES")]
try:
    RESULTS["unbalanced 8"] = score(unbalanced)
    if DESIGNED:
        prose = DESIGNED[:-1] + [{**DESIGNED[-1], "reply": f"This goes to the {DESIGNED[-1]['desk']} desk."}]
        RESULTS["designed, prose last"] = score(prose)
    print(pd.DataFrame(RESULTS).T.to_string())
except NotImplementedError:
    print("score not written yet")

# %% [markdown]
# 🔍 **Look at** · the unbalanced set sends messages no example resembles to the desk most examples show: models
# lean towards the label they saw most (Zhao et al., 2021, call it majority-label bias). The prose reply is copied by
# every answer: the examples teach the shape of the reply more strongly than the sentence asking for JSON.

# %% [markdown]
# ## 5 · Record the choice (3')
#
# ✏️ **Exercise** · Write `choose(results)`: among the variants whose replies all parsed, the one with the highest
# accuracy; on a tie, the one with fewer input tokens. Write one line to `artifacts/lab43/decision.md` naming the
# variant and its three numbers.

# %%
def choose(results: dict) -> str:
    # BEGIN SOLUTION
    ok = {k: v for k, v in results.items() if v["parsed"] == 1}
    return min(ok, key=lambda k: (-ok[k]["accuracy"], ok[k]["tokens"]))
    # END SOLUTION


# %%
try:
    best = choose(RESULTS)
    r = RESULTS[best]
    line = (f"- desk routing prompt: keep '{best}': accuracy {r['accuracy']}, parsed {r['parsed']}, "
            f"{r['tokens']} input tokens per call, on {len(EVAL)} evaluation messages\n")
    (OUT / "decision.md").write_text(line, encoding="utf-8")
    print(line)
    llm.check(best == "designed 9", "the designed set is kept")
except (NotImplementedError, ValueError, KeyError):
    print("choose not written yet")

# %% [markdown]
# 🔍 **Look at** · the tokens column. Nine examples are sent with every complaint: at 10,000 complaints a day they
# are most of the input bill of this call. They earn their place only because the table shows what they buy.

# %% [markdown]
# ## ✱ Stretch · State the exception in the instructions too
#
# A rule you can state belongs in the instructions as well; the examples then show it. Add the line
# `Any request for money back goes to FARES, whatever the cause.` and score the instructions alone and the designed set.

# %%
def stretch():
    # BEGIN SOLUTION
    stated = SYSTEM.replace("\nReply with JSON", "\nAny request for money back goes to FARES, whatever the cause.\nReply with JSON")
    for name, ex in (("no examples, rule stated", []), ("designed 9, rule stated", DESIGNED)):
        print(name, score(ex, stated))
    # END SOLUTION


try:
    stretch()
except NotImplementedError:
    print("✱ stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why must no example come from the evaluation set?
# <details><summary>Answer</summary>The model can copy the answer of an example it is then tested on, so the score
# measures memory of the prompt, not the routing of new messages.</details>
#
# 2. Three random draws of six examples scored 0.72, 0.89 and 0.89. What does the spread tell you?
# <details><summary>Answer</summary>That the choice of examples matters as much as the model: choose them on
# purpose, covering every desk and the exceptions, and measure the result on the evaluation set.</details>
#
# 3. Every reply copied a sentence instead of JSON. Where do you look first?
# <details><summary>Answer</summary>At the examples' replies, the last one first: models copy the shape the examples
# show.</details>
#
# **Carry forward.** The capstone's prompt variants are chosen the same way: measured on the evaluation set of
# Lab 4.1, with the decision line kept next to the prompt file.
