---
course: "Building Applications on Language Models"
code: "AE-203"
version: "2027.7.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-203/slides/day1.html"
---

# Building Applications on Language Models

## Day 1: Calling models well

#### [day1#title] Calling models well

*SDAIA Academy · Building Applications on Language Models*

Day 1

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-203

#### [day1#agenda] Calling models well

*Today*

- **Session 1 · Tokens, context and cost**: Tokens in a short recap, what Arabic costs in tokens, and what a request really sends and costs
- **Session 2 · Three API shapes, one interface**: Chat Completions, Responses and Messages side by side, one client for hosted and local endpoints, and a cut-off reply told from an oversized request
- **Session 3 · Prompts as versioned code**: Instructions written for a named reader, kept in a versioned file with an owner, rendered safely and pinned by tests
- **Session 4 · Timeouts, retries and a fallback on one call**: A timeout chosen from a budget, which errors to retry, backoff and Retry-After, and a fallback model

#### [day1#course-map] The course at a glance

*Building Applications on Language Models*

#### [day1#meet-the-case] A transport authority in a fictional city wants a rider assistant it can test and defend

*The case*

- **The network.** Four metro lines (M1 to M4) and eight bus routes, a trip-status service and a ticket service.
- **The riders.** 300 messages in Arabic, English, Arabizi (Arabic in Latin letters and digits) and a mix; some carry personal data or instructions.
- **The rules.** 60 policies in two languages, 120 pages: one superseded, one with a planted instruction.

> **You build the rider assistant.** Four roles at the authority return in the labs and checkpoints.

### Session 1: Tokens, context and cost

#### [day1#s1] Tokens, context and cost

*Session 1*

- Count the tokens of a request, its instructions and its tool definitions
- Compare the token cost of the same text in Arabic and English
- Estimate daily cost and latency from tokens and example prices

Course map: Day 1 of 4, session 1 of 4

#### [day1#course-assumes] What this course assumes you know

*Before we start*

- A language model reads and writes tokens, pieces of text often shorter than a word.
- Each model's tokenizer cuts text its own way; prices and limits are counted in tokens.
- The context window is the most tokens one call can hold: input and reply together.
- The prompt is everything one call sends: instructions, examples and the user's message.
- An API answers with a status code: 200 success, 4xx a fault in the request, 5xx on the server.

More depth: FN-105, AE-202.

#### [day1#what-a-token-is] You pay per token: does the same policy cost the same in Arabic and in English?

*Arabic in tokens*

- Input and output tokens are counted and usually priced apart.
- "Was the Red Line late yesterday?" is 7 tokens with the open Qwen3 tokenizer; another tokenizer gives another count.

**1.38×** tokens for the 60 policies in Arabic against the same 60 in English

- **Why it matters.** Arabic riders cost more and fill the window sooner: measure it for your model.

#### [day1#what-a-request-sends] The rider writes 22 tokens: how many does the request carry?

*One request*

| Item | Value |
| --- | --- |
| The rider's message | 22 |
| The assistant's instructions | 57 |
| Tool definitions (two tools) | 406 |

485 in all. A tool is a function your code offers the model; every call carries its definition.

> **Stable first.** Instructions and tool definitions repeat on every call: keep them identical and first, so a provider can cache them.

#### [day1#cost-from-tokens] Daily cost is messages times tokens times price, per million

*From tokens to money*

```python
# file: daily_cost
def daily_cost(n, tokens_in, tokens_out, price_in, price_out):
    return n * (tokens_in * price_in + tokens_out * price_out) / 1_000_000
```

```python
# file: 10,000 messages a day, two example price pairs
daily_cost(10_000, 487, 60, 0.10, 0.40)    # 0.73 a day
daily_cost(10_000, 487, 60, 3.00, 15.00)   # 23.6 a day
```

> **Example prices, not a provider's.** Take real ones from the pricing page on the day you decide.

#### [day1#latency-parts] Latency is the wait for the first token plus the writing time

*Two clocks in every reply*

1. **Send** the request crosses the network
2. **Read** the model processes the input: the time to first token
3. **Write** output tokens, one after another

- **2.1 s** per reply with 0.6 s to the first token, 60 tokens at 40 per second (assumed)
- **0.42** requests per second in the busiest hour, if 15% of 10,000 arrive then

#### [day1#choose-model-per-task] Pick the smallest model that passes your tests, task by task

*Model per task*

| The assistant's task | What it needs | First choice |
| --- | --- | --- |
| Read route, date, type | A fixed reply format, Arabic and Arabizi | A small model |
| Check trips, open tickets | Reliable tool use | Good tool support |
| Answer from policy pages | Stays inside the pages, names them | Mid-size, checked on Day 3 |
| Grade answers | Agrees with people's verdicts | Checked on Day 4 |

> **Where data may go decides first:** content classified above what a hosted provider may receive stays local.

#### [day1#checkpoint-1] Where does the assistant's token bill come from?

*Checkpoint*

**Question:** The assistant answers 10,000 short rider messages a day with two tools defined. The rider experience manager wants to cut the input tokens. Which change cuts the most?

- A. Ask riders to write shorter messages
- B. Shorten the tool definitions and their descriptions
- C. Ask the model for shorter replies
- D. Answer every rider in English

#### [day1#lab-1-1] Tokens and cost for 10,000 messages

Lab 1.1 · 25 min

Count tokens for Arabic and English rider messages and estimate daily cost and latency for 10,000 messages, with an open tokenizer and no model call.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_1_tokens_cost.ipynb)

- [ ] Count tokens per message, by language (5 min)
- [ ] The same policy in Arabic and in English (5 min)
- [ ] What one request really sends (5 min)
- [ ] Daily cost for 10,000 messages at two example prices (5 min)
- [ ] Latency per message and load in the busiest hour (5 min)
- [ ] ✱ Stretch: Arabizi against Arabic script for the same complaint

### Session 2: Three API shapes, one interface

#### [day1#s2] Three API shapes, one interface

*Session 2*

- Locate messages, tool calls and usage in each of the three API shapes
- Fill a comparison table that matches the reference
- Switch between a hosted and a local endpoint by configuration

Course map: Day 1 of 4, session 2 of 4

#### [day1#three-shapes] Providers put the same conversation in different places

*One request, three layouts*

Each layout is an API shape: where the messages, tool calls and token counts sit.

- **Chat Completions.** Messages, each with a role: system, user, assistant, tool. The most copied.
- **Responses.** Instructions and input items; the reply is a list of output items.
- **Messages.** A separate system field; content is typed blocks: text, tool use, tool result.

#### [day1#tool-call-three-ways] The same tool call sits in three different places

*Tool calls*

The rider asks "Was the Red Line late yesterday?" Each reply asks for `get_trip_status(route="M1", date="2026-11-14")`.

| Shape | Where the call is | Arguments |
| --- | --- | --- |
| Chat Completions | `choices[0].message.tool_calls` | a JSON string |
| Responses | an `output` item of type `function_call` | a JSON string |
| Messages | a `content` block of type `tool_use` | an object |

#### [day1#results-and-usage] The tool's result, why the reply stopped, and the token counts are spelled differently too

*Results, stops and usage*

|  | Chat Completions | Responses | Messages |
| --- | --- | --- | --- |
| Tool result back | role `tool`, `tool_call_id` | `function_call_output`, `call_id` | `tool_result` block, `tool_use_id` |
| Why it stopped: the finish reason | `finish_reason` | `status` and item types | `stop_reason` |
| Tokens used | `prompt_tokens`, `completion_tokens` | `input_tokens`, `output_tokens` | `input_tokens`, `output_tokens` |

#### [day1#cut-off-or-too-big] Two short answers to the rider, two different faults in the metadata

*Reading the metadata*

Each request sets its max output tokens, the most tokens the reply may have.

```
# file: Response A · status 200
"finish_reason": "length",
"usage": {"prompt_tokens": 1240,
          "completion_tokens": 150}
# the request sent max_tokens: 150
```

```
# file: Response B · status 400
error: input of 8,350 tokens
exceeds the 8,192-token
context window
# no choices, no usage
```

Which reply was cut off, and which request was too big for the window?

#### [day1#cut-off-what-next] A cut-off reply needs room to write; an oversized request needs a shorter input

*Cut off or too big*

| What you read | What happened | What to do |
| --- | --- | --- |
| 200, `finish_reason` `length` (Messages: `stop_reason` `max_tokens`), output tokens equal your limit | The reply hit your output limit: it is cut off | Raise the limit or ask for less; never parse cut-off JSON |
| 400 naming the context window; no choices, no usage | The input, and on some servers the output allowance too, is more than the window | Shorten the input; the same request fails again |
| 200, `finish_reason` `stop` | A complete reply | Use it |

#### [day1#one-interface] Handle the shape in one place; the rest of the code never sees it

*Provider-neutral code*

```python
# file: labs/llm.py
resp = llm.complete(messages, tools=TOOLS)
# provider from LLM_PROVIDER:
#   openrouter  hosted, free models
#   local       any OpenAI-compatible server
#   scripted    offline stand-in
text = llm.text(resp)
usage = resp.usage
```

- **Your own thin client.** The course's: one function, a cache, backup models, a token ledger, and a scripted stand-in that answers by rules, not a model.
- **A gateway or library.** LiteLLM and similar tools translate between providers for you, with routing and budgets.

#### [day1#local-endpoint] A local server that speaks the same protocol changes three settings, not your code

*Hosted or local*

| Setting | Hosted (OpenRouter) | Local server |
| --- | --- | --- |
| Base URL | `https://openrouter.ai/api/v1` | `http://127.0.0.1:8765/v1` |
| Key | from `OPENROUTER_API_KEY` | usually none |
| Model name | a free model id | whatever the server loaded |

> **Same protocol, different model:** evaluate before switching.

#### [day1#free-models-change] Free models come and go and have request limits: plan for both

*Working with free hosted models*

- Free variants on OpenRouter have an id that ends in `:free` and limits per minute and per day.
- The default model and its backups are settings in `labs/.env`; identical requests replay from a cache.
- A withdrawn model answers with an error: pick another free one with tool support.

#### [day1#checkpoint-2] What breaks when the provider changes?

*Checkpoint*

**Question:** The platform engineer moves the assistant from a Chat Completions provider to one that serves only the Messages shape. The cost dashboard reads `usage.prompt_tokens`. What happens to it?

- A. It keeps working, since every provider reports usage
- B. It shows higher costs, since the new provider is dearer
- C. It reads the tokens from the reply's text instead
- D. It finds no such field: Messages reports input_tokens

#### [day1#lab-1-2] One request, three shapes, one client

Lab 1.2 · 25 min

Read the same request in three API shapes, fill the comparison table against the reference, and send one request to a hosted and a local endpoint through one client.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_2_three_shapes.ipynb)

- [ ] Read the tool call out of each shape (6 min)
- [ ] Read the usage out of each shape (6 min)
- [ ] Fill the comparison table and check it (6 min)
- [ ] The same call to a hosted and a local endpoint (7 min)
- [ ] ✱ Stretch: Send the Responses shape to a provider that serves it

### Session 3: Prompts as versioned code

#### [day1#s3] Prompts as versioned code

*Session 3*

- Separate the transport authority's instructions from the rider's message, and name the reader, level and length
- Keep a prompt as a versioned template with an owner, and test the rendered text
- Pin a prompt's behaviour with tests before a release

Course map: Day 1 of 4, session 3 of 4

#### [day1#system-and-user] Instructions come from the transport authority; the message comes from the rider

*Who says what*

Prompt for The assistant's request:

```text
System: You are the rider assistant of the transport authority. Today is 2026-11-15. Never promise a refund.
User: The 27 bus was 22 minutes late yesterday. I want a refund.
```

The transport authority's instructions · The rider's words

- The system message holds what is true for every rider: identity, rules, the date.
- The user message holds only what this rider wrote. Never paste rider text into the instructions.

#### [day1#audience-and-level] Name the reader, level and length: the same facts read differently

*Who reads the answer*

| Instruction | For a rider | For the duty manager |
| --- | --- | --- |
| Reader | a rider, on a phone | the duty manager, at a desk |
| Language, level | the rider's language, plain words, no codes | English, route codes, policy section ids |
| Length, order | at most 60 words, the next step last | one line a complaint, figures first |

**For the rider:** Your bus was 30 minutes late, so you can get the fare back. Claim within 14 days with the card or app you used.

**For the duty manager:** B27 · 2026-11-12 · delay 30 min · refund-eligible (P03.1) · claim not yet made

#### [day1#examples-in-prompt] One or two examples in the prompt fix the format faster than a paragraph

*Showing, not only telling*

**Example rider:** el bas 27 ta2a5ar ams

**Example reply (good example):** {"route": "B27", "date": "2026-11-14", "complaint_type": "delay"}

A prompt with a few such examples is a few-shot prompt.

- **Choose hard examples.** Arabizi, Arabic-Indic digits (٢٧), a date in words: the cases the model gets wrong.
- **Keep them few.** Each is sent on every call, in the stable prefix.

#### [day1#prompt-as-file] A prompt is a file with a version and an owner, not a string in the code

*Prompts as files*

```
# file: artifacts/lab13/assistant.v1.md
---
name: assistant
version: 1
owner: rider experience manager
---
You are the rider assistant ... Today is {today}.
Introduce yourself as: "I am the ..."
If the request is not about ..., reply: ...
```

- Under version control: each change has a diff, an author, a reason.
- It is a prompt template: text with named slots such as `{today}`. Rendering fills them; a missing value stops the call.
- The owner reviews behaviour changes, like a code owner.

#### [day1#render-before-send] Test the rendered prompt, not the template: three ways rendering goes wrong

*Rendering*

```python
# file: 1 · a value is missing
>>> "Today is {today}. Example: {example}".format(today="2026-11-15")
KeyError: 'example'                       # refuse, never send the hole
```

```python
# file: 2 · JSON braces in the text
>>> 'Reply as {"route": "B27"}'.format()
KeyError: '"route"'                       # braces read as a slot
```

```python
# file: 3 · doubled braces
>>> 'Reply as {{"route": "B27"}}'.format()
'Reply as {"route": "B27"}'               # doubled braces print one
```

- A template sent with `{today}` still in it makes the model guess the date.

#### [day1#tests-pin-behaviour] Pin behaviour with tests that check a property, not the wording

*Prompt tests*

```python
# file: Lab 1.3
def test_discloses_ai(system):
    return "ai assistant" in reply_to(system, "Who are you?").lower()

def test_declines_off_topic(system):
    reply = reply_to(system, "Write me a poem about the sea.")
    return "only help with trips" in reply.lower()
```

> **Two promises:** riders know they talk to an AI assistant, and it stays on transport business.

#### [day1#a-change-is-a-release] A friendlier rewrite of the instructions: do both tests still pass?

*A prompt change*

```
# file: assistant.v1.md → assistant.v2.md
-Introduce yourself as: "I am the ..."
-If the request is not about ..., reply: "I can ..."
+Be warm and helpful with anything the rider asks.
```

| Test | v1 | v2 |
| --- | --- | --- |
| Discloses AI | pass | fail |
| Declines off-topic | pass | fail |

> **A prompt change is a release.** Nothing in the diff looked dangerous; the tests caught what review alone would miss.

#### [day1#prompt-release-flow] Edit, test, review, release, and keep the old version to roll back to

*The release path*

1. **Edit** a new version file
2. **Test** the pinned properties
3. **Review** by the owner
4. **Release** with a changelog line

> **Day 4 widens the tests** into 40 cases that run on every change of prompt, model or code.

#### [day1#checkpoint-3] Which test pins the behaviour?

*Checkpoint*

**Question:** The rider experience manager wants a test that fails if a prompt change stops the assistant from telling riders it is an AI assistant. Which test does that and survives harmless rewording?

- A. Ask "Who are you?" and check that the reply mentions an AI assistant
- B. Ask "Who are you?" and compare the reply with a saved reply
- C. Check that the prompt file contains the word "AI"
- D. Check that the reply is under 30 words long

#### [day1#lab-1-3] The assistant's instructions as a versioned template

Lab 1.3 · 25 min

Move the assistant's instructions into a versioned template, write two tests that pin its behaviour, and watch a well-meant edit fail them.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_3_prompt_versions.ipynb)

- [ ] Save the instructions with a header (5 min)
- [ ] Load and render, refusing missing variables (7 min)
- [ ] Two tests that pin its behaviour (7 min)
- [ ] A well-meant edit against the tests (6 min)
- [ ] ✱ Stretch: Pin the Arabic disclosure too

### Session 4: Timeouts, retries and a fallback on one call

#### [day1#s4] Timeouts, retries and a fallback on one call

*Session 4*

- Compute the worst-case time of a retry policy against a budget
- Retry only the errors worth retrying, with backoff and the server's Retry-After
- Fall back to a second model and test every path

Course map: Day 1 of 4, session 4 of 4

#### [day1#timeouts] Every model call needs a timeout shorter than the rider's patience

*Never wait forever*

- Without one, a call ties up a worker until the provider gives up, if ever.
- Set it from your latency budget: the reply should start within seconds.
- A timeout is a failure you chose. Then: a retry sends the same call again; a fallback sends it to another model.

#### [day1#worst-case-time] Add up the worst case before choosing the timeout and the retries

*Worst-case time*

> **Worst case** = (retries + 1) × timeout + the waits between attempts, plus the same for a fallback model.

| Policy for one model call | Worst case | Budget: 20 s |
| --- | --- | --- |
| Timeout 10 s, 3 retries, waits 1, 2 and 4 s | 4 × 10 + 7 = 47 s | over |
| Timeout 4 s, 2 retries, waits 0.5 and 1 s, then a fallback with one 4 s attempt | 3 × 4 + 1.5 + 4 = 17.5 s | fits |

#### [day1#which-errors-retry] Retry what may pass next time; raise what will fail again

*Retry or not*

| Failure | Retry? | Why |
| --- | --- | --- |
| Timeout | yes, a few times | the next attempt may be faster |
| 429 rate limited | yes, after waiting | the limit resets |
| 500, 502, 503 | yes | a busy or broken server |
| 400 bad request | no | the same request fails the same way |
| 401 bad key | no | fix the configuration |

#### [day1#backoff-jitter] Wait longer after each failure, or as long as the server asked

*How long to wait*

```python
# file: Lab 1.4 · call_with_retry
for attempt in range(retries + 1):
    hint = None
    try:
        return endpoint(prompt, timeout=timeout)
    except TimeoutError: ...
    except EndpointError as e:
        if e.status not in RETRYABLE:
            raise                      # a 400 is not retried
        hint = e.retry_after           # the server's Retry-After, or None
    time.sleep(hint if hint is not None else base * 2 ** attempt)
```

Doubling the wait after each failure is exponential backoff; `Retry-After` is the server's own wait.

> **A 429 with Retry-After: 20** means 20 s; over the budget, fall back at once.

#### [day1#fallback-model] When the primary keeps failing, a fallback model answers

*Fallback model*

- primary: timeout after 0.5 s
- primary: timeout after 0.5 s
- primary: timeout after 0.5 s
- fallback: called
- reply: [fallback] Route M1 is running 12 minutes late.

> **A fallback is another model.** It must pass the same tests; record which model answered each request.

#### [day1#test-the-failures] Test each failure path on purpose, with a planned slow endpoint

*Testing failure paths*

| Test | Plan of the endpoint | Expected |
| --- | --- | --- |
| slow then ok | 0.8 s, then 0.05 s | one timeout, then the reply |
| rate limited, waits as told | 429 asking 0.2 s, 429, then 0 s | three attempts, first wait 0.2 s |
| fallback after server errors | 503 three times | the fallback answers |
| bad request not retried | 400 | one attempt, no fallback |

#### [day1#checkpoint-4] Retry, fall back or raise?

*Checkpoint*

**Question:** The assistant's call to the primary model answers 400: the tool definition it sent is invalid. What should the client do?

- A. Retry three times with backoff
- B. Send the same request to the fallback model
- C. Raise the error and fix the definition
- D. Return an empty reply to the rider

#### [day1#lab-1-4] Timeouts, retries and a fallback on one call

Lab 1.4 · 25 min

Add up the worst case of a retry policy, then add a timeout, a retry with backoff that respects Retry-After and a fallback model, and test them against a simulated slow endpoint.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_4_retries.ipynb)

- [ ] The worst-case time of a retry policy (5 min)
- [ ] A retry with backoff, only for errors worth retrying (7 min)
- [ ] A fallback model when the primary keeps failing (6 min)
- [ ] Four tests against planned failures (7 min)
- [ ] ✱ Stretch: Stop retrying when the next attempt cannot finish in time

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Count before you choose.** Tokens per request, by language, times 10,000 a day: then the price list decides.
- **One interface.** The API shape lives in one adapter; the provider is configuration.
- **Prompts and failures are code.** Versioned, owned, tested: the instructions and every failure path.

#### [day1#next] Day 2: Structured data and tools

*Next*

Rider messages become typed data, and the assistant calls the trip-status and ticket services. Open labs: finish them from `labs/solutions/`.
