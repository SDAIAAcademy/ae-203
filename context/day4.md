---
course: "Building Applications on Language Models"
code: "AE-203"
version: "2027.9.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-203/slides/day4.html"
---

# Building Applications on Language Models

## Day 4: Evaluate, choose and ship

#### [day4#title] Evaluate, choose and ship

*SDAIA Academy · Building Applications on Language Models*

Day 4

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-203

#### [day4#agenda] Evaluate, choose and ship

*Today*

- **Session 1 · A small evaluation set**: Golden cases across extraction, tool use and grounded answers, checked by code, run on every change
- **Session 2 · One model grader, checked against labels**: A binary faithfulness grader and its agreement with human labels before it is trusted
- **Session 3 · Examples in the prompt, chosen with the evaluation set**: Examples for a routing task and its reply format, chosen and measured on an evaluation set, with the biases random or unbalanced examples bring
- **Session 4 · Packaging the assistant as a service**: A web API around the assistant, a health check, a typed request refused before any model call, tests on recorded responses, configuration and cost

#### [day4#review-day3] A perfect citation to the wrong rule

*Review of Day 3*

**Question:** The assistant answers "claims are made within 7 days [P31.2]". P31.2 exists, was among the passages given, and states exactly that. Which check should have stopped the answer?

- A. The citation exists
- B. The citation was among the passages given
- C. The cited page is in force
- D. The passage supports the answer

### Session 1: A small evaluation set

#### [day4#s1] A small evaluation set

*Session 1*

- Write golden cases with code-based checks
- Report pass rates per category
- Re-run the set after a change and compare

Course map: Day 4 of 4, session 1 of 4

#### [day4#why-eval-set] One command that says what still works, before anyone changes anything

*Knowing what still works*

- Prompts, models and thresholds change weekly; **trying a few messages by hand** misses what broke elsewhere.
- A golden case is **an input, the day it arrived, and what must be true** of the output; together they are the evaluation set.
- Checked **by code**: the same for everyone, in seconds.
- Forty cases will not prove the assistant is good; they show quickly when it got **worse**, a regression.

- **In the case study.** The rider experience manager asks for one number per category before every release: extraction, tool use and grounded answers.

#### [day4#golden-cases] Forty cases across the three things the assistant does

*Golden cases*

| Category | Cases | What must be true |
| --- | --- | --- |
| Extraction | 15 | route, date, complaint type and refund flag equal the gold fields |
| Tool use | 10 | get_trip_status called with the gold arguments; the answer holds the gold number |
| Grounded | 15 | cites the gold section and holds the gold words, or abstains for the 5 unanswerable |

```
# file: data/eval/golden.jsonl
{"id": "GC-26", "category": "grounded", "input": "How much is a single fare across two zones?",
 "received": "2026-11-15", "expect": {"cite": "P01.1", "answer_contains": "6", "abstain": false}}
```

#### [day4#check-per-category] A check per category, each returning pass and a reason

*Checks by code*

```python
# file: Lab 4.1 · check_case()
if case["category"] == "extraction":
    obj, _, err = assistant.extract(case["input"], case["received"])
    wrong = [k for k in e if obj.model_dump(mode="json").get(k) != e[k]]
    return not wrong, f"wrong {wrong}" if wrong else "ok"
out = w.answer(case["input"], case["received"])
if e["abstain"]:
    return out["abstained"], "ok" if out["abstained"] else "answered"
ok = not out["abstained"] and e["cite"] in out["citations"] and e["answer_contains"] in out["answer"]
```

> **The reason matters as much as the verdict:** it says where to look first.

#### [day4#run-results] The first run: which category fails, and why?

*The first run*

| Category | Passed |
| --- | --- |
| Extraction | 16 of 16 |
| Tool use | 10 of 10 |
| Grounded | 11 of 16 |
| **All 42** | **88%** |

- **Right section, wrong sentence.** GC-28, 29, 31: cites the gold section, quotes a sentence without the fact.
- **Wrong section.** GC-30, 34: retrieval ranked another page first.

#### [day4#change-rerun] Change one setting, run the whole set again

*Re-run after a change*

**0.69 → 0.62** grounded pass rate when the abstention threshold drops from 7 to 4

- **What changed.** GC-36, "Can I pay with cryptocurrency?", is now answered from the payments page instead of declined.

> **The platform engineer's change answered more questions** and made one more wrong. Only the full re-run showed it.

#### [day4#checkpoint-1] A case that fails for the wrong reason

*Checkpoint*

**Question:** The data protection officer finds that a golden case fails because its gold date is wrong: the message says Thursday, which was the 12th, but the label says the 13th. The release is today. What should she do?

- A. Correct the label, note why in the history, and re-run the whole set
- B. Delete the case so the run passes
- C. Leave it; one failure does not matter
- D. Copy the assistant's answer into the label

#### [day4#lab-4-1] Forty golden cases

Lab 4.1 · 25 min

Write code-based checks for 40 golden cases, run them against the assistant, report pass rates per category, and re-run after one change.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_1_eval_set.ipynb)

- [ ] Read the cases and write two of your own (6 min)
- [ ] A check per category (7 min)
- [ ] Run the set: pass rates per category (6 min)
- [ ] Change one setting and re-run (6 min)
- [ ] ✱ Stretch: A run log with a timestamp and the commit

### Session 2: One model grader, checked against labels

#### [day4#s2] One model grader, checked against labels

*Session 2*

- Write a binary grader prompt with a parsable verdict
- Measure agreement and kappa against labels
- Decide when a model grader can be trusted

Course map: Day 4 of 4, session 2 of 4

#### [day4#when-model-grades] Some properties need a reader: is the answer faithful, every claim supported by its passage?

*When code cannot check*

- **Code can check.** The citation exists, the number appears, the JSON is valid, the answer abstained.
- **A reader is needed for.** An answer that adds "you also get a free day pass" to a passage that never said so.

> A model grader (LLM-as-a-judge; LLM: large language model) is a model that judges replies, **with its own errors.** Measure it before trusting its numbers.

#### [day4#grader-prompt] One binary question, defined, with a verdict code can parse

*The grader's prompt*

```
# file: Lab 4.2 · grader_prompt()
You are a strict grader of faithfulness. An answer is faithful when every claim
and every number in it appears in the passage. Anything the passage does not
state, even if true elsewhere, makes it unfaithful. Reply with one JSON object
and nothing else: {"verdict": "PASS" or "FAIL", "reason": "one sentence"}.
```

> **Unparsed is not FAIL.** Count replies that cannot be parsed separately; never guess them.

#### [day4#labels] Thirty answers labelled by people, with the kind of fault

*Labels by people*

- **18** faithful: the answer repeats what the passage says
- **6** a changed number: SAR 16 becomes SAR 18
- **6** an unsupported addition: a promise the passage never made

#### [day4#kappa] Kappa scores agreement with no credit for what chance alone would reach

*Agreement beyond chance*

- **A grader that always says PASS.** Agrees on the 18 faithful answers: agreement 0.60, kappa 0.
- **The formula.** kappa = (p_o - p_e) / (1 - p_e): p_o is the share where grader and label agree, p_e the chance both say PASS plus the chance both say FAIL.

> **The transport authority's rule, set before the run:** trust the grader when agreement is at least 0.85 and kappa at least 0.6.

#### [day4#grader-results] Same grader, same answers, inputs swapped: what happens to agreement?

*Order of the inputs*

| Order of the inputs | Agreement | Kappa | Verdicts that changed |
| --- | --- | --- | --- |
| Passage, then answer | 1.00 | 1.00 | - |
| Answer, then passage | 0.40 | 0.00 | 18 of 30 |

> **Read the disagreements, not only the rate.** Every faithful answer turned to FAIL when the order changed.

#### [day4#checkpoint-2] Can this grader be used?

*Checkpoint*

**Question:** A grader reaches agreement 0.87 on the 30 labels. It catches every changed number but misses four of the six unsupported additions. The operations control duty manager wants to report its pass rate for grounded answers.

- A. Yes: 0.87 is above the 0.85 rule
- B. No: a grader that misses anything cannot be used
- C. Yes, after relabelling the four additions as faithful
- D. Yes for changed numbers, with its weakness on additions stated next to every result

#### [day4#lab-4-2] A faithfulness grader against labels

Lab 4.2 · 25 min

Write a binary faithfulness grader and measure its agreement with 30 labelled answers.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_2_grader.ipynb)

- [ ] The grader prompt (6 min)
- [ ] Grade one answer and parse the verdict (7 min)
- [ ] Agreement and kappa on 30 labels (6 min)
- [ ] Read the disagreements (6 min)
- [ ] ✱ Stretch: Swap the order of passage and answer

### Session 3: Examples in the prompt, chosen with the evaluation set

#### [day4#s3] Examples in the prompt, chosen with the evaluation set

*Session 3*

- Design prompt examples that cover every label and both sides of each exception
- Score prompt variants on accuracy, parse rate and input tokens
- Record the chosen variant with its numbers

Course map: Day 4 of 4, session 3 of 4

#### [day4#examples-teach] One example pair, sent before the real message

*Examples in the prompt*

**Example message:** Metro M1 was 12 minutes late on Friday and I missed my appointment. I want a refund.

**Example reply (good example):** {"desk": "FARES"}

- **The task's mapping.** Six desks are named in the instructions. One rule is not: any request for money back goes to FARES, whatever the cause.
- **The reply's shape.** Each example reply is the exact JSON the code parses.

#### [day4#score-variants] Score every prompt variant on the same set: accuracy, parse rate, tokens

*Scoring variants*

Instructions and no examples: a zero-shot prompt.

- **0.81** right desk, 36 messages, zero-shot
- **0.92** replies that parsed as the JSON asked for
- **140** input tokens per call

> **Six messages per desk**, fixed by a seed; two of the six fares messages ask for money back after a delay, two after a cancellation.

#### [day4#random-draws] Six random examples: does the score depend on the draw?

*Random examples*

| Draw | Accuracy | What the draw does not show |
| --- | --- | --- |
| Seed 1 | 0.89 | OPS, CONDUCT, the money-back exception |
| Seed 2 | 0.89 | FOUND, ACCESS, the money-back exception |
| Seed 3 | 0.72 | FOUND, GENERAL, the money-back exception |

> **An exception needs its ordinary case beside it.** A draw whose only delay asks for money back sends every delay to FARES.

#### [day4#design-examples] Design the examples: every label, both sides of each exception, none from the set

*Designed examples*

- One example per desk, each an ordinary case.
- The exception and its ordinary case: a delay to FARES with money asked, a delay to OPS without. The same pair for a cancellation.
- English, Arabic and Arabizi among them.
- No example taken from the evaluation set.
- The last example not from the most common desk: models lean to what they saw last, a recency bias. Every reply in the same JSON.

- **1.00** accuracy with the 9 designed examples; all parsed
- **619** input tokens per call, against 140 without examples

#### [day4#two-traps] Two other sets of examples

*Two more sets*

| Set | Accuracy | Parsed | What happened |
| --- | --- | --- | --- |
| Eight: six from OPS, one FOUND, one FARES | 0.78 | 1.00 | messages no example resembles go to OPS: majority-label bias |
| Designed 9, last reply written as a sentence | 0.00 | 0.00 | every reply copied the sentence |

> **Replies tend to copy the shape the examples show**, even against the instruction: keep the parse rate in every score.

#### [day4#variant-table] Choose the variant on the table, and write the choice down

*Choosing a variant*

| Variant | Accuracy | Parsed | Input tokens |
| --- | --- | --- | --- |
| No examples | 0.81 | 0.92 | 140 |
| Random 6, best of three draws | 0.89 | 1.00 | 422 |
| **Designed 9** | **1.00** | **1.00** | **619** |
| No examples, money-back rule stated | 0.92 | 0.92 | 156 |

> **About 480 extra tokens a call** is 4.8 million input tokens a day at 10,000 complaints: the table shows what they buy.

#### [day4#ask-for-steps] Ask for the steps before the answer, and score the change

*Steps before the answer*

**Rider, 12 November:** My metro was late on 28 October. Can I still claim? **Write the steps, then the answer.**

**Reply (good example):** Claims are made within 14 days. From 28 October to 12 November is 15 days. Answer: no.

- **What it is.** Chain-of-thought prompting: ask for the steps, or show them in examples.
- **When it helps.** Mostly calculation and logic. Much less on other tasks.
- **What it costs.** Output tokens: a longer wait, a larger bill.

Sources: Wei et al. (2022); Sprague et al. (ICLR 2025).

#### [day4#printed-reasoning] Are the printed steps the reason for the answer?

*Models that reason by themselves*

- **Reasoning models write steps by themselves.** Asking them to think step by step is not needed, and can make the result worse.
- **You still pay.** Hidden steps are billed as output tokens: read the usage record.
- **Printed steps are not evidence.** A model can leave out what really decided its answer. Check the answer, the citation and the score.

Sources: OpenAI, Reasoning best practices (read December 2026); Chen et al. (2025).

#### [day4#checks-elsewhere] Personal data and prompt injections are checked around the model, not by it

*What the reference assistant also does*

- The reference assistant of Lab 4.4 masks phone numbers, ID numbers and names before the model and the log, flags instruction-like text in messages and documents, and blocks a refund promise in the reply.
- Keep these provided checks switched on in the capstone, and state what they do not cover.

AE-207 designs and measures such checks.

#### [day4#check-examples] Why do general questions go to operations?

*Checkpoint*

**Question:** The assistant's desk prompt has eight examples: six routed to OPS, one to FOUND and one to FARES. On the evaluation set, general questions are sent to OPS. What is the most likely cause, and the fix?

- A. The model is too small: move to a larger model
- B. The examples lean to OPS: one per desk, then score the set again
- C. The temperature is too high: set it to zero
- D. OPS needs more examples so the model learns it better

#### [day4#lab-4-3] Examples chosen with the evaluation set

Lab 4.3 · 25 min

Route 36 rider messages to six desks with the instructions alone, with random examples, with a designed set and with two flawed sets, and record which variant to keep.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_3_examples.ipynb)

- [ ] Score a prompt variant: accuracy, parse rate, tokens (6 min)
- [ ] Random examples, and what they miss (5 min)
- [ ] Design the examples (7 min)
- [ ] Two sets that go wrong (4 min)
- [ ] Record the choice (3 min)
- [ ] ✱ Stretch: State the exception in the instructions too

### Session 4: Packaging the assistant as a service

#### [day4#s4] Packaging the assistant as a service

*Session 4*

- Wrap the assistant in a web API with a health check
- Test the service on recorded model responses
- Report cost per 1,000 requests from measured usage

Course map: Day 4 of 4, session 4 of 4

#### [day4#service-shape] Two endpoints, typed at the door

*Packaging the assistant as a service*

```python
# file: Lab 4.4 · make_app()
@app.get("/health")
def health():
    return {"status": "ok", "provider": llm.PROVIDER,
            "model": llm.MODEL}

@app.post("/ask", response_model=Reply)
def ask(req: Ask) -> Reply:
    out = w.answer(req.text, req.received)
    return Reply(answer=out["answer"], ...)
```

- **Ask.** text of 1 to 2,000 characters; an optional date. An empty message is refused before any model call.
- **Reply.** answer, kind, citations, abstained, flags, and the AI disclosure. Never the input.

#### [day4#record-replay] Record the model's responses once; replay them in every test

*Record and replay*

1. **Record** call the model, store each response under a hash of the request
2. **Replay** return the stored response; no network, no key
3. **Unknown request** raise, so a test never reaches the model by accident

> **43 responses for 12 cases.** The stored responses are the tape: data to read in review, commit with the tests, re-record on purpose.

#### [day4#tests] Four tests, in 1.6 seconds, with no network

*Service tests*

| Test | What it protects |
| --- | --- |
| /health answers 200 without the model | monitoring that costs nothing |
| /ask answers every recorded case exactly as recorded | parsing, tools and checks after a refactor |
| An empty message is refused with 422 | validation before any call |
| An unrecorded request raises | tests that cannot spend money by accident |

#### [day4#bad-body-status] A bad body sent to a typed handler and to one written by hand: what status comes back?

*Bad requests*

| Handler | Body sent | Status and reply |
| --- | --- | --- |
| Typed: `ask(req: Ask)` | closing brace missing | 422, `json_invalid` |
| Typed | valid JSON, `txt` for `text` | 422, `missing`: "Field required" |
| By hand: `json.loads(await request.body())` | either body | 500, no detail |

> **A 500 says "our fault"**: clients retry a body that can never pass, and the alert points at the wrong team.

#### [day4#cost-1000] Cost per 1,000 requests, from measured use on a realistic mix

*Cost per 1,000 requests*

- **1.7** model calls per request on the 40 golden cases
- **841 / 70** input and output tokens per request
- **0.11 to 3.58** per 1,000 requests at the two example prices of Lab 1.1

> **The mix decides the bill.** A complaint that checks status and opens a ticket makes four calls; a question makes one.

#### [day4#capstone-shape] The capstone repository is this lab, finished

*From lab to capstone*

- **Service and tests.** /health and /ask, tests on a tape, settings from the environment.
- **Evaluation.** At least 40 cases, run logs with timestamps and commits, two measured runs.
- **README.** Results, the grader's agreement, cost per 1,000 requests, known limits.

#### [day4#checkpoint-4] A test that failed overnight

*Checkpoint*

**Question:** The assistant's tests call the hosted model directly. They passed yesterday and failed this morning; nobody changed the code. The rider experience manager asks what to fix first.

- A. Re-run the tests until they pass
- B. Delete the failing test
- C. Run the tests on recorded responses, and measure the live model in the evaluation set
- D. Set temperature to 0 and keep calling the model

#### [day4#lab-4-4] The assistant as a tested web service

Lab 4.4 · 25 min

Wrap the assistant in a web API with a health check and run the tests against recorded model responses; report cost per 1,000 requests.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_4_service.ipynb)

- [ ] The API: health and ask (6 min)
- [ ] Record and replay model responses (7 min)
- [ ] Tests on the recorded responses (6 min)
- [ ] Configuration and cost per 1,000 requests (6 min)
- [ ] ✱ Stretch: Run the service and call it from the command line

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **Measure every change.** The whole set, every time, with the run logged.
- **Trust graders on evidence.** Agreement and kappa against labels, weaknesses stated.
- **Choose examples with the set.** Every label, both sides of each exception, measured, and the choice written down.

#### [day4#next] Capstone: Capstone project presentations

*Next*

Build your assistant on one of the three cases, run your evaluation twice, and write the README. Unfinished labs can be finished at home with the solutions folder.
