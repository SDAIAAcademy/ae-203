# %% [markdown]
# # Lab 3.1 · Conversations the model does not remember
#
# Day 3 · Session 1 (Conversations the model does not remember) · 25 min.
#
# A rider of the case organisation, a public transport authority in a fictional city, asks about a late bus, then asks
# "and on Thursday?". The model keeps nothing between two calls: whatever it should know about the conversation, your
# code sends again. You resend the history, watch the input tokens grow turn by turn, trim the history to a budget while
# keeping the facts that matter as state, and keep each rider's conversation apart in a store keyed by conversation id.
#
# **Reference state.** `assistant.extract` (Lab 2.1's extraction, with its repairs) and the ten rider messages below.
#
# **Tasks**
# - [ ] 1 · One turn that sends the history again (6')
# - [ ] 2 · Ten turns: input tokens per turn and in total (6')
# - [ ] 3 · Trim to a budget, and keep the facts as state (7')
# - [ ] 4 · A store keyed by conversation id (6')
# - [ ] ✱ Stretch · What trimming saved over the ten turns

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

import copy
import datetime as dt

import llm
import assistant

TODAY = "2026-11-15"
SYSTEM = ("You are the rider assistant of the transport authority. Today is {today}. Answer the rider's latest "
          "message, using the conversation so far.{facts}")
print(llm.describe())

# %% [markdown]
# ## 1 · One turn that sends the history again (6')
#
# A chat API keeps no memory between calls: each request carries the whole conversation the model should see. The
# history is a list of `user` and `assistant` messages that your code keeps.
#
# ✏️ **Exercise** · Write `turn(history, text, facts="")` that sends the system prompt, the history and the new rider
# message, and returns `(reply, new_history)`. `new_history` is a new list: the old one plus the rider's message and the
# reply. Keep the response's `usage.prompt_tokens` in the global list `INPUT_TOKENS`.

# %%
INPUT_TOKENS: list[int] = []


def turn(history: list[dict], text: str, facts: str = "") -> tuple[str, list[dict]]:
    # BEGIN SOLUTION
    system = SYSTEM.format(today=TODAY, facts=facts)
    messages = [{"role": "system", "content": system}, *history, {"role": "user", "content": text}]
    resp = llm.complete(messages)
    INPUT_TOKENS.append(resp.usage.prompt_tokens)
    reply = llm.text(resp)
    return reply, [*history, {"role": "user", "content": text}, {"role": "assistant", "content": reply}]
    # END SOLUTION


# %%
FIRST, FOLLOW_UP = "Was the 27 bus late yesterday? I want my money back.", "And on Thursday?"
try:
    r1, h = turn([], FIRST)
    r2_alone, _ = turn([], FOLLOW_UP)   # a second call that forgets the first
    r2, h = turn(h, FOLLOW_UP)          # the same message, with the history sent again
except NotImplementedError:
    r1 = r2 = "For B27 on 2026-11-14: ..."
    r2_alone, h = "Which route and which day do you mean? ...", []
print("turn 1           :", r1)
print("turn 2, no history:", r2_alone)
print("turn 2, history   :", r2)
llm.check("Which route" in r2_alone and "B27" in r2, "without the history the follow-up lost its bus; with it, B27")

# %% [markdown]
# 🔍 **Look at** · the follow-up has no route in it. The model could only answer about B27 because your code sent the
# first message again. Some APIs keep the conversation on the provider's side and take only the new message with an id
# of the previous response; the earlier turns are still read by the model, and the provider's documentation says they
# are still billed as input tokens.

# %% [markdown]
# ## 2 · Ten turns: input tokens per turn and in total (6')
#
# ✏️ **Exercise** · Write `run(turns, keep=None)`: play the rider's messages in order with `turn`, starting from an
# empty history, and return `(replies, tokens)`, where `tokens` lists the input tokens of each call. `keep` is a
# function applied to the history before each turn (step 3); `None` keeps everything.

# %%
TEN = [FIRST, FOLLOW_UP, "How long do I have to claim?", "Do I claim in the app or at the station?",
       "Is the refund the whole fare?", "I paid with my card, not the app.", "Will it come back to the same card?",
       "How many days does it take?", "Can I claim for my return trip too?",
       "So can I claim for both days?"]


def run(turns: list[str], keep=None) -> tuple[list[str], list[int]]:
    # BEGIN SOLUTION
    history, replies, tokens = [], [], []
    for text in turns:
        if keep:
            history = keep(history)
        before = len(INPUT_TOKENS)
        reply, history = turn(history, text)
        replies.append(reply)
        tokens.append(INPUT_TOKENS[before])
    return replies, tokens
    # END SOLUTION


# %%
try:
    replies, full = run(TEN)
    print("input tokens per turn:", full)
    print(f"total input over 10 turns: {sum(full):,} | ten separate calls: {10 * full[0]:,} | last reply: {replies[-1]}")
    llm.check(all(b > a for a, b in zip(full, full[1:])), "every turn sends more input than the one before")
except NotImplementedError:
    full = []
    print("run not written yet")

# %% [markdown]
# 🔍 **Look at** · each turn adds the rider's message and the reply, so turn *n* sends about *n* times as much as
# turn 1, and the total over a conversation grows with the square of its length. A long conversation is the most
# expensive request your application makes, and it can outgrow the context window.

# %% [markdown]
# ## 3 · Trim to a budget, and keep the facts as state (7')
#
# ✏️ **Exercise** · Write `trim(history, budget)`: keep the most recent **whole turns** (a rider message and its
# reply) whose tokens, counted with `llm.count_tokens`, fit within `budget`; drop older turns.
#
# Trimming drops the first message, and with it the bus. Keep what the conversation established as **state** instead:
# a small dict your code updates from each rider message with `assistant.extract`, and sends as one line of the system
# prompt.

# %%
def trim(history: list[dict], budget: int) -> list[dict]:
    # BEGIN SOLUTION
    kept, used = [], 0
    for i in range(len(history) - 2, -1, -2):  # whole turns, newest first
        pair = history[i:i + 2]
        cost = sum(llm.count_tokens(m["content"]) for m in pair)
        if used + cost > budget:
            break
        kept, used = pair + kept, used + cost
    return kept
    # END SOLUTION


def update_state(state: dict, text: str) -> dict:
    """The route and date the conversation has established so far: a new value replaces an old one."""
    found, _, _ = assistant.extract(text, TODAY)
    new = dict(state)
    if found:
        new.update({k: str(v) for k, v in {"route": found.route, "date": found.date}.items() if v})
    return new


def facts_line(state: dict) -> str:
    return f"\nKnown facts: route={state.get('route')} date={state.get('date')}" if state else ""


# %%
BUDGET = 150
try:
    trimmed_replies, trimmed = run(TEN, keep=lambda h: trim(h, BUDGET))
    history, state = [], {}
    for text in TEN:  # the same ten turns, trimmed, with the state line
        state = update_state(state, text)
        reply, history = turn(trim(history, BUDGET), text, facts=facts_line(state))
    print("trimmed, last reply      :", trimmed_replies[-1])
    print("trimmed + state, last    :", reply, "| state:", state)
    print("input tokens, trimmed    :", trimmed)
    llm.check("Which route" in trimmed_replies[-1] and "B27" in reply, "trimming lost the bus; the state line kept it")
    llm.check(max(trimmed) < max(full), "the trimmed conversation stays under the full one")
except NotImplementedError:
    print("trim not written yet")

# %% [markdown]
# 🔍 **Look at** · the state line costs about 20 tokens and survives any trimming. Choose what goes in it on purpose:
# the facts later turns depend on (route, date, ticket id), not a summary of everything.

# %% [markdown]
# ## 4 · A store keyed by conversation id (6')
#
# A web service answers many riders at once, so the history and state live in a store, looked up by a conversation id
# the app sends with each message. Two riders must never see each other's turns.
#
# ✏️ **Exercise** · Write `Store.load(cid)` and `Store.save(cid, history, state, day)`. `load` returns **copies**
# (`copy.deepcopy`) of the history and state, or an empty pair for a new id; `save` keeps copies and the day.

# %%
class Store:
    def __init__(self, keep_days: int = 30):
        self.rows: dict[str, dict] = {}
        self.keep_days = keep_days

    def load(self, cid: str) -> tuple[list[dict], dict]:
        # BEGIN SOLUTION
        row = self.rows.get(cid)
        return (copy.deepcopy(row["history"]), copy.deepcopy(row["state"])) if row else ([], {})
        # END SOLUTION

    def save(self, cid: str, history: list[dict], state: dict, day: str) -> None:
        # BEGIN SOLUTION
        self.rows[cid] = {"history": copy.deepcopy(history), "state": copy.deepcopy(state), "day": day}
        # END SOLUTION

    def expire(self, today: str) -> int:
        """Remove conversations not touched for keep_days days; returns how many."""
        cutoff = dt.date.fromisoformat(today) - dt.timedelta(days=self.keep_days)
        old = [cid for cid, row in self.rows.items() if dt.date.fromisoformat(row["day"]) < cutoff]
        for cid in old:
            del self.rows[cid]
        return len(old)


def answer(store: Store, cid: str, text: str, day: str = TODAY) -> str:
    history, state = store.load(cid)
    state = update_state(state, text)
    reply, history = turn(trim(history, BUDGET), text, facts=facts_line(state))
    store.save(cid, history, state, day)
    return reply


# %%
store = Store()
try:
    answer(store, "conv-A", "The 27 bus was late yesterday.")
    answer(store, "conv-B", "The green line was late on Monday.")
    a, b = answer(store, "conv-A", FOLLOW_UP), answer(store, "conv-B", FOLLOW_UP)
    print("A:", a)
    print("B:", b)
    llm.check("B27" in a and "M2" in b, "each rider's follow-up is answered from their own conversation")
    store.save("conv-C", [], {}, "2026-10-01")
    print("expired:", store.expire(TODAY), "| left:", sorted(store.rows))
except NotImplementedError:
    print("Store not written yet")

# %% [markdown]
# 🔍 **Look at** · a stored conversation is personal data about a rider. `keep_days` is a decision with an owner, not
# a default: the store needs the same retention rule as any other rider record.

# %% [markdown]
# ## ✱ Stretch · What trimming saved over the ten turns

# %%
def stretch():
    # BEGIN SOLUTION
    INPUT_TOKENS.clear()
    history, state = [], {}
    for text in TEN:
        state = update_state(state, text)
        _, history = turn(trim(history, BUDGET), text, facts=facts_line(state))
    with_state = sum(INPUT_TOKENS)
    print(f"full history {sum(full):,} input tokens | trimmed with state {with_state:,} "
          f"| saved {1 - with_state / sum(full):.0%}, before the tokens the extraction calls cost")
    # END SOLUTION


try:
    stretch()
except NotImplementedError:
    print("✱ stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. The rider's second message is "and on Thursday?". Why did the model ask which bus, and what fixes it?
# <details><summary>Answer</summary>The model keeps nothing between calls; the first message was not in the request.
# Send the history again with every call (or the facts it established).</details>
#
# 2. A conversation's first turn sends 80 input tokens and each turn adds about 50. About how many input tokens does
# turn 10 send?
# <details><summary>Answer</summary>About 80 + 9 × 50 = 530, against 80 for a single question.</details>
#
# 3. An API keeps the conversation on the provider's side and you send only the new message. Does the input bill shrink?
# <details><summary>Answer</summary>No: the earlier turns are still read and billed as input. It saves sending them,
# not paying for them.</details>
#
# **Carry forward.** Lab 3.2 searches the transport authority's policies. The reference assistant of Lab 4.4 answers one
# message at a time; if your capstone assistant holds conversations, keep them with the store of step 4.
