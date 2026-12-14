# Changes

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

## 2027.2.0 (2026-11-24)

- Added: `cut-off-or-too-big` and `cut-off-what-next` (day 1, session 2): telling a reply cut off by the output limit from a request too large for the context window, from the response metadata.
- Added: `connection-per-call` (day 1, session 2): connection set-up per model call, and one client made once and reused. `llm.client()` in the labs now reuses its client; Lab 1.2 checks it.
- Added: `buffered-stream` and `find-the-buffer` (day 1, session 4): finding the server on the way that buffers a streamed reply, from first and last byte at each hop. Lab 1.4 has a look-at cell with a buffering relay.
- Added: `deadline-trace` and `pass-the-deadline` (day 2, session 3): passing the caller's deadline down the chain and not starting work that cannot finish. Lab 2.3 has a look-at cell, `run_tool_by`.
- Added: `bad-body-status` and `client-error-reply` (day 4, session 4): a body that is not JSON answered with 4xx, never 5xx, and what the client does next. Lab 4.4 has a look-at cell that checks it on Wasil's app.
- Fixed: the trip-status call in `wasil.py` and in the Lab 2.3 solution now returns at its timeout instead of waiting for the slow call to end.
- Questions: five practice questions in `assessments/bank.json` (`lo1-cut-off-reply`, `lo1-client-reuse`, `lo7-buffered-stream`, `lo3-caller-deadline`, `lo7-bad-json-status`), and one more checkpoint question at the end of Labs 1.2, 1.4, 2.3 and 4.4.
- Shortened: `free-models-change` and `timeouts` (day 1), `mcp-concept` (day 2) and the walk-through on `capstone-shape` (day 4). The notes of the new slides name the neighbouring slides to show briskly, so each session keeps its length.
- Sources: RFC 9110, the gRPC deadlines guide and the HTTPX clients page. Every new figure is computed by `labs/_tools/call_artifacts.py`.
