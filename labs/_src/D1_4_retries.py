# %% [markdown]
# # Lab 1.4 · Timeouts, retries and a fallback on one call
#
# Day 1 · Session 4 (Timeouts, retries and a fallback on one call) · 25 min.
#
# Free hosted models are busy at the worst moments. You add up how long a rider can wait under a retry policy, then
# wrap one call in a timeout, a retry with backoff that respects the server's Retry-After, and a fallback model, and
# test each path against a simulated slow endpoint: no model needed, the failures happen when the test says so.
#
# **Reference state.** `llm.SlowEndpoint`, a stand-in API that waits or fails according to a plan you give it.
#
# **Tasks**
# - [ ] 1 · The worst-case time of a retry policy (5')
# - [ ] 2 · A retry with backoff, only for errors worth retrying (7')
# - [ ] 3 · A fallback model when the primary keeps failing (6')
# - [ ] 4 · Four tests against planned failures (7')
# - [ ] ✱ Stretch · Stop retrying when the next attempt cannot finish in time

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

import time
import llm
from llm import EndpointError, SlowEndpoint

print(SlowEndpoint([0.1])("Was the Red Line late?", timeout=1.0))

# %% [markdown]
# ## 1 · The worst-case time of a retry policy (5')
#
# A retry policy decides how long a rider can wait. In the worst case every attempt runs to its timeout and every wait
# is taken: `(retries + 1) * timeout + the waits`, plus the same again for a fallback model, if there is one. Waits
# double from `base_delay`: `base_delay`, `2 * base_delay`, `4 * base_delay`, ...
#
# ✏️ **Exercise** · Write `worst_case(timeout, retries, base_delay, fallback=None)` that returns the worst-case seconds.
# `fallback` is another `(timeout, retries, base_delay)` policy, or `None`. Then compare two policies against the budget
# of the case organisation, a public transport authority in a fictional city: a reply, or a message that the reply is
# delayed, within 20 seconds.

# %%
def worst_case(timeout: float, retries: int, base_delay: float, fallback: tuple | None = None) -> float:
    # BEGIN SOLUTION
    total = (retries + 1) * timeout + sum(base_delay * 2 ** a for a in range(retries))
    return total + (worst_case(*fallback) if fallback else 0.0)
    # END SOLUTION


# %%
BUDGET = 20.0
POLICIES = {"patient: 10 s, 3 retries, waits from 1 s": (10.0, 3, 1.0, None),
            "short: 4 s, 2 retries, waits from 0.5 s, then a fallback once": (4.0, 2, 0.5, (4.0, 0, 0.5))}
try:
    for name, policy in POLICIES.items():
        w = worst_case(*policy)
        print(f"{name:62} worst case {w:5.1f} s  {'fits' if w <= BUDGET else 'over'} the {BUDGET:.0f} s budget")
    llm.check(worst_case(10.0, 3, 1.0) == 47.0, "4 attempts of 10 s and waits of 1, 2 and 4 s: 47 s")
except NotImplementedError:
    print("worst_case not written yet")

# %% [markdown]
# 🔍 **Look at** · the patient policy waits up to 47 s, longer than any rider stays in a chat. The short one stays within
# 20 s even when the fallback is slow too. Choose the timeout from the budget, not from a library default.

# %% [markdown]
# ## 2 · A retry with backoff, only for errors worth retrying (7')
#
# Retry a timeout, a 429 (rate limit) and a 5xx (server error). Do **not** retry a 400: the same request will fail the
# same way. Between attempts wait `base_delay * 2**attempt`, unless the server said how long to wait: an
# `EndpointError` has `retry_after` (seconds, from a Retry-After header) or `None`.
#
# ✏️ **Exercise** · Write `call_with_retry(endpoint, prompt, timeout, retries, base_delay)`. It returns the reply, or
# raises the last error after `retries` retries. Record each attempt in the list `log` as `(attempt, outcome)` and each
# wait in `waits`.

# %%
RETRYABLE = (429, 500, 502, 503, 504)


def call_with_retry(endpoint, prompt: str, timeout: float = 0.5, retries: int = 3, base_delay: float = 0.05,
                    log: list | None = None, waits: list | None = None) -> str:
    log = [] if log is None else log
    waits = [] if waits is None else waits
    # BEGIN SOLUTION
    for attempt in range(retries + 1):
        hint = None
        try:
            reply = endpoint(prompt, timeout=timeout)
            log.append((attempt, "ok"))
            return reply
        except TimeoutError as e:
            log.append((attempt, "timeout"))
            last = e
        except EndpointError as e:
            log.append((attempt, e.status))
            if e.status not in RETRYABLE:
                raise
            last, hint = e, e.retry_after
        if attempt < retries:
            wait = hint if hint is not None else base_delay * 2 ** attempt
            waits.append(wait)
            time.sleep(wait)
    raise last
    # END SOLUTION


# %%
log, waits = [], []
try:
    reply = call_with_retry(SlowEndpoint([0.8, (429, 0.3), 0.1]), "status of M1?", log=log, waits=waits)
except NotImplementedError:
    reply, log, waits = "[primary] Route M1 is running 12 minutes late.", [(0, "timeout"), (1, 429), (2, "ok")], [0.05, 0.3]
print(reply, log, "waits", waits)
llm.check([o for _, o in log] == ["timeout", 429, "ok"], "a timeout and a 429 were retried, the third attempt answered")
llm.check(waits == [0.05, 0.3], "the first wait is the backoff, the second the server's Retry-After")

# %% [markdown]
# ## 3 · A fallback model when the primary keeps failing (6')
#
# ✏️ **Exercise** · Write `call_with_fallback(primary, fallback, prompt, ...)`: try the primary with retries; if it
# still fails with a retryable error or a timeout, try the fallback with the same retries. A 400 is raised at once.

# %%
def call_with_fallback(primary, fallback, prompt: str, timeout: float = 0.5, retries: int = 2,
                       log: list | None = None) -> str:
    log = [] if log is None else log
    # BEGIN SOLUTION
    try:
        return call_with_retry(primary, prompt, timeout, retries, log=log)
    except EndpointError as e:
        if e.status not in RETRYABLE:
            raise
    except TimeoutError:
        pass
    log.append(("fallback", fallback.name))
    return call_with_retry(fallback, prompt, timeout, retries, log=log)
    # END SOLUTION


# %%
log = []
try:
    reply = call_with_fallback(SlowEndpoint([0.8, 0.8, 0.8]), SlowEndpoint([0.05], name="fallback"), "M1?", log=log)
except NotImplementedError:
    reply = "[fallback] Route M1 is running 12 minutes late."
print(reply, log)
llm.check(reply.startswith("[fallback]"), "the fallback answered after three timeouts")

# %% [markdown]
# ## 4 · Four tests against planned failures (7')
#
# Three tests are written. ✏️ **Exercise** · Write the fourth, `test_bad_request_is_not_retried`: a 400 must be
# raised after exactly one attempt, and the fallback must not be called.

# %%
def test_slow_then_ok():
    log = []
    assert call_with_retry(SlowEndpoint([0.8, 0.05]), "q", timeout=0.5, log=log).startswith("[primary]")
    assert [o for _, o in log] == ["timeout", "ok"]


def test_rate_limited_waits_as_told():
    log, waits = [], []
    call_with_retry(SlowEndpoint([(429, 0.2), 429, 0.0]), "q", log=log, waits=waits)
    assert len(log) == 3 and waits[0] == 0.2


def test_fallback_after_server_errors():
    assert call_with_fallback(SlowEndpoint([503, 503, 503]), SlowEndpoint([0.0], name="fallback"), "q").startswith("[fallback]")


def test_bad_request_is_not_retried():
    # BEGIN SOLUTION
    primary, fallback, log = SlowEndpoint([400]), SlowEndpoint([0.0], name="fallback"), []
    try:
        call_with_fallback(primary, fallback, "q", log=log)
        raise AssertionError("a 400 must be raised")
    except EndpointError as e:
        assert e.status == 400
    assert primary.calls == 1 and fallback.calls == 0
    # END SOLUTION


# %%
results = {}
for test in (test_slow_then_ok, test_rate_limited_waits_as_told, test_fallback_after_server_errors, test_bad_request_is_not_retried):
    try:
        test()
        results[test.__name__] = "pass"
    except NotImplementedError:
        results[test.__name__] = "not written"
    except AssertionError as e:
        results[test.__name__] = f"FAIL {e}"
print(results)
passed = list(results.values()).count("pass")
llm.check(passed == 4, f"{passed} of 4 tests pass")

# %% [markdown]
# 🔍 **Look at** · `llm.complete` does the same for real providers: on a 429 or a 5xx it moves to the next model of
# `LLM_FALLBACKS`. Read it in `labs/llm.py`, and notice two things: it does not wait between attempts yet, and
# `llm.client()` sets the library's own `max_retries` to 0. A library that retries on its own, under your retries,
# multiplies the attempts: 3 of its retries inside 3 of yours is up to 16 attempts.

# %% [markdown]
# ## ✱ Stretch · Stop retrying when the next attempt cannot finish in time
#
# Give `call_with_retry` a total limit in seconds. Before each attempt, if the time left is shorter than one timeout,
# stop and raise, so the caller can show the rider the delayed-reply message within the budget.

# %%
def stretch():
    # BEGIN SOLUTION
    def call_within(endpoint, prompt: str, limit: float, timeout: float = 0.5, base_delay: float = 0.05) -> str:
        start, attempt = time.monotonic(), 0
        while True:
            if limit - (time.monotonic() - start) < timeout:
                raise TimeoutError(f"no time left for another attempt within {limit} s")
            try:
                return endpoint(prompt, timeout=timeout)
            except TimeoutError:
                pass
            except EndpointError as e:
                if e.status not in RETRYABLE:
                    raise
            time.sleep(base_delay * 2 ** attempt)
            attempt += 1

    t0 = time.monotonic()
    try:
        call_within(SlowEndpoint([0.8] * 10), "q", limit=1.2)
    except TimeoutError as e:
        print(f"{e}, after {time.monotonic() - t0:.2f} s")
    # END SOLUTION


try:
    stretch()
except NotImplementedError:
    print("✱ stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. A call has a timeout of 10 s, 3 retries and waits of 1, 2 and 4 s. How long can the rider wait in the worst case?
# <details><summary>Answer</summary>4 attempts of 10 s plus 7 s of waiting: 47 s, before any fallback.</details>
#
# 2. A request fails with 400 because the tool definition is invalid. Retry or fallback?
# <details><summary>Answer</summary>Neither: the request is wrong and will fail everywhere. Raise it and fix the
# code.</details>
#
# 3. A 429 arrives with Retry-After: 20, and your backoff would wait 1 s. What do you do?
# <details><summary>Answer</summary>Wait what the server asked, or, if 20 s does not fit the budget, go to the fallback
# at once; retrying after 1 s only meets the limit again.</details>
#
# 4. The client library retries twice on its own, and your code retries three times. How many attempts can one call
# make?
# <details><summary>Answer</summary>(2 + 1) × (3 + 1) = 12. Count the library's retries in the worst case, or turn them
# off as `llm.client()` does.</details>
#
# **Carry forward.** In the service of Lab 4.4, every model call runs under the client's timeout, and the timeout of
# the trip-status service is a setting.
