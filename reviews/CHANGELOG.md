# Changes

## 2027.9.0 (2026-12-22)

The designed examples of Lab 4.3 follow their own rule, and Day 4 teaches prompts that ask for steps. No data, checkpoint key or practice-question key changed.

- Lab 4.3: the designed set now has nine examples, not eight. The ninth is an ordinary cancellation, beside the cancellation that asks for money back, as the lab's own advice says ("an exception needs its ordinary case next to it"). A new check looks for both ordinary cases. Accuracy goes from 0.94 to 1.00, input tokens per call from 540 to 619; in quick mode from 0.89 to 1.00 and from 565 to 644. Random draws, the unbalanced set and the variants without examples score as before.
- Slides `design-examples`, `two-traps` and `variant-table` with their notes carry the new figures; the examples cost about 480 extra tokens a call, 4.8 million a day (it was 400 and 4 million).
- Two new slides on Day 4, session 3: `ask-for-steps` (chain-of-thought prompting: what it is, when it helps, what it costs) and `printed-reasoning` (reasoning models write steps by themselves, and printed steps are not evidence), with their sources.
- The four sources of these slides are in the source lists of course.json and the README, and the new term is in the term list.

## 2027.8.0 (2026-12-20)

The course promises only what it holds, and Lab 2.2 counts its repairs correctly. No data, checkpoint key or practice-question key changed.

- Assessment: the supervised entry quiz and exit check are no longer promised, because the course holds no paper for them. Their 20% is shared among the other parts: the capstone repository is now 75% of the grade (it was 60%) and the live defence 25% (it was 20%). Passing is 70% overall, with at least 60% on the capstone rubric.
- AI policy: the first attempts at Labs 2.1 and 2.3 stay without AI assistance; only the check leaves the sentence.
- Pre-work: the course never held a pre-work file. The README now gives a short list to revise before Day 1, the setup of the labs and the practice questions as a self-check; the format line says so.
- Lab 2.2, solution: the message sent to the human queue counts as 2 repairs, which it had, not 3. The lab prints 0.22 mean attempts, as the slide `repair-loop` says, not 0.24. The notes of that slide and the answer key no longer explain a difference.

## 2027.7.0 (2026-12-20)

Corrections after a check of every figure against the labs' full runs on the stand-in. No lab computation, data, checkpoint key or practice-question key changed.

- Day 1: the example replies of `audience-and-level` use a delay that is in the data (B27, 2026-11-12, 30 minutes); the `checkpoint-4` notes no longer say the health check of Lab 4.4 reports errors.
- Day 2: `repair-loop` shows 0.22 repairs per message (11 on 50), not 0.24, and its notes and the answer key say why Lab 2.2 prints 0.24; `loop-trace` says the workflow made two calls for this message; the stem, two reasons and the explanation of `review-day1` are shorter so that the answered checkpoint fits.
- Day 3 notes: the 120 pages are 12,927 tokens (`why-retrieve`); the invented citation fails four checks, in force among them (`what-a-citation-proves`).
- Day 4: the grader of `checkpoint-2` has agreement 0.87, which four misses on 30 labels allow; `checkpoint-1` no longer names a real case; the two errors left in `design-examples` are ordinary cancellations sent to the wrong desk; a complaint with a ticket makes four model calls (`cost-1000`).
- Lab text, in the labs, their solutions and their sources: Lab 1.1 (checkpoint answer 2), Lab 1.4 and Lab 2.4 (carry forward), Lab 2.3 ("bas 21"), Lab 3.1 (the state line costs about 20 tokens), Lab 4.4 (four model calls). `labs/README.md`: Lab 4.1 makes about 150 model calls and Lab 4.4 about 110.
- Practice question `lo5-unparsed`: the stem says an unparsed reply gives no verdict, and option A now reports one agreement on all 30, so only the key is right.

## 2027.6.0 (2026-12-20)

Trainer notes only: no slide text, lab, data, checkpoint key or practice question changed.

- Four questions whose answer the room could already read are replaced: day 1 `timeouts` (which option to try first, and why) and `test-the-failures` (what each test must count or read), day 2 `repair-loop` (why stop at two repairs), day 4 `when-model-grades` (what mistakes to expect from a model grader).
- Day 1 `cut-off-what-next`: the question comes after each press, when the row is there to read.
- Day 4 `change-rerun`: the prediction comes before press 1, which shows the result, and names the change.

## 2027.5.0 (2026-12-15)

Pacing and terms: the slides now introduce the standard terms where the course teaches or first needs them, and reveal results after the room has predicted them. No data, capstone brief, checkpoint key or practice-question key changed.

- Added: `course-assumes` (day 1, session 1), a five-line recap of what the course assumes (language model and token, tokenizer, context window, prompt, status code), each line a fragment; `what-a-token-is` is now the course's own question on Arabic token cost, not a recall slide.
- Added: `why-retrieve` (day 3, session 2), split from `grounding-pipeline`: where an answer should come from, with a one-line recap of hallucination, and the terms grounded and retrieval-augmented generation (RAG).
- Terms: 58 terms are introduced on the slide that teaches or first needs them (`<dfn>`), among them few-shot, zero-shot, prompt template, max output tokens, finish reason, schema, constrained decoding, structured outputs, JSON mode, tool calling, prompt injection, stateless, grounded, abstention, golden case, evaluation set, model grader (LLM-as-a-judge), faithfulness, recency bias and majority-label bias. One-line recap callouts for regular expressions and temperature (day 2) and for vectors (day 3); corpus is introduced where the room first meets it, under the grounded request (day 3, session 3).
- Headings: result-first headings on predict-then-reveal slides became questions or neutral statements, with the result in the last fragment; no kicker, heading or slide label shows a result the notes ask the room to predict; every kicker names the idea instead of a lab step (the lab step moved to the speaker notes).
- Fragments: slides with three or more points, a flow, a comparison or a result to predict reveal in speaking order; every edited slide's notes say what each press shows and the question to ask before it.
- Added: `course-map` (day 1, after the agenda), the whole course map (engine 1.1.0), and the `terms` list in `course.json`: `academy check` now warns if a slide uses one of the 58 terms where no `<dfn>` defines it.
- Pointers to other courses moved to small text or the speaker notes (FN-105, AE-202, AE-207, AE-302, AE-304, AE-308); the day 1 agenda no longer says "recalled from FN-105".
- Day 1 `checkpoint-4`: "tool schema" became "tool definition" in the stem and in option C (key unchanged).
- Day 2 `digit-trap`: its column headings now render (they were code on the dark header), its recap says what `\d` and `[0-9]` stand for, and each verdict gives its reason.
- Labs and practice questions: lines that used a term before the slides introduce it are reworded, keys unchanged: Lab 1.3 and Lab 3.4 carry-forward notes no longer say "evaluation set" (Day 4), Lab 1.4 checkpoint question 2 says "tool definition" (as on the slides), Lab 1.2 checkpoint answer 3 no longer says "chat template", in the labs, their solutions and their sources in `labs/_src`; practice questions `lo1-shape-arguments` (option C and its misconception: "the instructions", not "the system prompt"), `lo4-superseded` (option D: "the search score a passage needs", not "the abstention threshold"), `lo1-template-braces` ("call the model again up to three times", not "retry") and `lo4-measure-search` ("learned vectors" and "these pages", not "embeddings" and "this corpus").
- Day 1 `cost-from-tokens` notes: the 487 tokens are the lab's average request; the 485 of `what-a-request-sends` is message MSG-002 alone. Both figures stand.
- Words on slides: day 1 2,635 to 2,591, day 2 2,168 to 2,168, day 3 2,265 to 2,300, day 4 2,218 to 2,197.

## 2027.4.0 (2026-12-15)

- Bank: `lo1-audience-register`, an exam-style practice question on instructions written for a named reader, with the language, length and codes a test can check (day 1, session 3, `audience-and-level`).

## 2027.3.0 (2026-12-15)

Track alignment: AE-203 keeps client-side model calling. Service integration goes to AE-204, masking and injection checks to AE-207, search depth to AE-304, agent memory and MCP depth to AE-302.

- Added: Day 3 session 1, "Conversations the model does not remember" (`no-memory`, `history-is-a-list`, `tokens-grow`, `provider-side-state`, `trim-and-state`, `store-by-id`, `test-follow-ups`, `check-history`) and Lab 3.1 `D3_1_conversation`: the history resent with every call, input tokens per turn, trimming by whole turns with a state line, one history per conversation id. The stand-in model answers from the history it is sent.
- Added: Day 4 session 3, "Examples in the prompt, chosen with the evaluation set" (`examples-teach`, `score-variants`, `random-draws`, `design-examples`, `two-traps`, `variant-table`, `checks-elsewhere`, `check-examples`) and Lab 4.3 `D4_3_examples`: random draws against a designed set that covers every desk and the money-back exception, an unbalanced set and a last reply in prose, scored on 36 messages for accuracy, parse rate and tokens. New outcome LO6; the capstone rubric row "Safety checks and limits" becomes "Prompt design and stated limits".
- Added: `audience-and-level`, `render-before-send` and `worst-case-time` (day 1), `constrained-limits` and `call-is-a-request` (day 2), `three-searches` and `how-many-passages` (day 3).
- Changed: Lab 1.4 is "Timeouts, retries and a fallback on one call": worst-case time against a budget, Retry-After honoured, four failure tests. `backoff-jitter` now shows Retry-After and points to AE-204.
- Changed: Lab 3.2 measures the provided BM25, vector and hybrid searches (by language, the cause of each miss, hit@k against passage tokens) instead of building them.
- Removed: `connection-per-call`, `streaming`, `buffered-stream`, `find-the-buffer` (day 1); `deadline-trace`, `pass-the-deadline` (day 2); `fixed-windows`, `fts-index`, `windows-cite-wrong`, `bm25`, `vectors`, `rrf` and the old checkpoint 1 (day 3); `checks-around-model`, `mask-pii`, `flag-instructions`, `before-after`, `safe-log`, the old checkpoint 3 and `client-error-reply` (day 4). Labs `D3_1_chunking` and `D4_3_safety_checks` removed; the reference assistant keeps its provided checks.
- Questions: 20 new practice questions in `assessments/bank.json`, one per teaching session plus four; 13 removed (10 on removed content, 3 replaced by new questions on the same point).
- Sources: removed RFC 9110, gRPC deadlines, HTTPX, SQLite FTS5, Python sqlite3 and Presidio; added the OpenAI function calling, structured outputs and conversation state guides, and Zhao et al., "Calibrate Before Use" (ICML 2021), on examples in prompts.
- Case names: the case organisation is described ("a public transport authority in a fictional city", then "the transport authority") instead of named, and its rider assistant is no longer named; the travel card and the travel app replace the named card and app; five station names that are real districts or roads are coded labels (District D-01 to D-04, Road R-01). The helper modules are `labs/transit.py` (still imported as `D`) and `labs/assistant.py` (`assistant.Assistant`); the settings are `AE203_QUICK`, `ASSISTANT_STATUS_TIMEOUT` and `ASSISTANT_ABSTAIN_BELOW`; the stand-in model id is `stand-in`; Lab 1.3 saves `assistant.v1.md`. Questions that named the organisation are reworded so the planted search and abstention results hold (QA-14; QU-03, QU-08, QU-14, QU-20 and GC-38 now say "you" or "your"). Figures that moved with the shorter or longer names: Lab 1.1 Arabic 43.6 and Arabizi 42.1 tokens per 100 characters, corpus ratio 1.38, a request of 485 tokens with 57 for the instructions, 23.6 a day at the higher example price; Lab 2.4 loop 24,437 tokens; Lab 3.1 82 to 803 input tokens per turn, 4,412 over ten turns against 820, 2,333 with trimming; Lab 3.2 vectors 0.93 / 0.97 / 0.95 and 0.90 on English with one same-page miss, QA-23's top passage P42.2, 291 passage tokens at k = 8; Lab 3.4 answerable best-score median 13.6 and maximum 21.8, unanswerable maximum 15.5; Lab 4.3 140, 422, 540 and 156 input tokens per call; Lab 4.4 841 input and 70 output tokens per request, 3.58 per 1,000 requests (practice question `lo7-cost` recomputed). Every other reference figure is unchanged.
- Review fixes: Day 1 session 1's `what-a-token-is` and `arabic-token-tax` are merged into one recall slide, `what-a-token-is` (tokens from FN-105; AE-202 Day 3 teaches tokenizers and the cost of Arabic in depth), keeping Lab 1.1's 1.38× measurement; the per-language bars move to its notes. The local setup now clones into `ae-203/labs` (was `llm-applications/labs`).

## 2027.2.0 (2026-11-24)

- Added: `cut-off-or-too-big` and `cut-off-what-next` (day 1, session 2): telling a reply cut off by the output limit from a request too large for the context window, from the response metadata.
- Added: `connection-per-call` (day 1, session 2): connection set-up per model call, and one client made once and reused. `llm.client()` in the labs now reuses its client; Lab 1.2 checks it.
- Added: `buffered-stream` and `find-the-buffer` (day 1, session 4): finding the server on the way that buffers a streamed reply, from first and last byte at each hop. Lab 1.4 has a look-at cell with a buffering relay.
- Added: `deadline-trace` and `pass-the-deadline` (day 2, session 3): passing the caller's deadline down the chain and not starting work that cannot finish. Lab 2.3 has a look-at cell, `run_tool_by`.
- Added: `bad-body-status` and `client-error-reply` (day 4, session 4): a body that is not JSON answered with 4xx, never 5xx, and what the client does next. Lab 4.4 has a look-at cell that checks it on the assistant's app.
- Fixed: the trip-status call in the reference assistant (now `assistant.py`) and in the Lab 2.3 solution now returns at its timeout instead of waiting for the slow call to end.
- Questions: five practice questions in `assessments/bank.json` (`lo1-cut-off-reply`, `lo1-client-reuse`, `lo7-buffered-stream`, `lo3-caller-deadline`, `lo7-bad-json-status`), and one more checkpoint question at the end of Labs 1.2, 1.4, 2.3 and 4.4.
- Shortened: `free-models-change` and `timeouts` (day 1), `mcp-concept` (day 2) and the walk-through on `capstone-shape` (day 4). The notes of the new slides name the neighbouring slides to show briskly, so each session keeps its length.
- Sources: RFC 9110, the gRPC deadlines guide and the HTTPX clients page. Every new figure is computed by `labs/_tools/call_artifacts.py`.
