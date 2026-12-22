---
course: "Building Applications on Language Models"
code: "AE-203"
version: "2027.9.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-203/index.html"
---

# Building Applications on Language Models

بناء التطبيقات القائمة على النماذج اللغوية

AI Engineering Track · 4 teaching days + capstone day · 26 hours · Level 200

Build a tested bilingual assistant service on any language model: typed outputs, tools, conversations, grounded answers and evaluation

Participants build a bilingual rider assistant for a fictional transit authority on top of any language model, hosted or open-weight. They call models through a provider-neutral interface with timeouts, retries and a fallback, extract validated structured data from rider messages, add tool calls to a synthetic trip-status service, keep conversations on the client, ground answers in a policy corpus with citations and abstention, write a small evaluation set and choose the examples in a prompt with it. The result is a small tested web service.

**Who it is for:** Practitioners. Graduates and early-career developers who have completed the FN courses or passed the placement test, and software engineers moving into AI work.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with a short revision list before Day 1 and a tracked follow-up task

## The case study

**A city public transport authority.** The case organisation is a public transport authority in a fictional city, with four metro lines and eight bus routes. Participants build its bilingual rider assistant: token and cost estimates, one client for hosted and local models, versioned instructions, retries, typed extraction from 300 rider messages in Arabic, English and Arabizi, tool calls to a trip-status and a ticket service, conversations kept and trimmed by the client, grounded answers with citations and abstention over 120 policy pages, a 40-case evaluation set with a validated model grader, prompt examples chosen on an evaluation set, and a tested web service. All data is synthetic and generated with a fixed seed.

## The course

### Day 1: Calling models well

Slides: https://sdaiaacademy.github.io/ae-203/slides/day1.md

- **Session 1: Tokens, context and cost**
  - Count the tokens of a request, its instructions and its tool definitions
  - Compare the token cost of the same text in Arabic and English
  - Estimate daily cost and latency from tokens and example prices
  - [Lab 1.1: Tokens and cost for 10,000 messages](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_1_tokens_cost.ipynb)
- **Session 2: Three API shapes, one interface**
  - Locate messages, tool calls and usage in each of the three API shapes
  - Fill a comparison table that matches the reference
  - Switch between a hosted and a local endpoint by configuration
  - [Lab 1.2: One request, three shapes, one client](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_2_three_shapes.ipynb)
- **Session 3: Prompts as versioned code**
  - Separate the transport authority's instructions from the rider's message, and name the reader, level and length
  - Keep a prompt as a versioned template with an owner, and test the rendered text
  - Pin a prompt's behaviour with tests before a release
  - [Lab 1.3: The assistant's instructions as a versioned template](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_3_prompt_versions.ipynb)
- **Session 4: Timeouts, retries and a fallback on one call**
  - Compute the worst-case time of a retry policy against a budget
  - Retry only the errors worth retrying, with backoff and the server's Retry-After
  - Fall back to a second model and test every path
  - [Lab 1.4: Timeouts, retries and a fallback on one call](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_4_retries.ipynb)

### Day 2: Structured data and tools

Slides: https://sdaiaacademy.github.io/ae-203/slides/day2.md

- **Session 1: Schemas for model output**
  - Write a schema whose constraints catch wrong values
  - Request output under a JSON Schema response format, and know what it does not guarantee
  - Measure the valid-output rate on a sample of messages
  - [Lab 2.1: Route, date and complaint type as a typed object](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_1_schemas.ipynb)
- **Session 2: Validation, retry and fallback**
  - Turn a validation error into a repair message
  - Cap the retries of a repair loop
  - Route failures to a human queue and measure against a target
  - [Lab 2.2: Repair, cap and a human queue](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_2_repair_fallback.ipynb)
- **Session 3: Tool calling**
  - Define a tool from a typed argument model
  - Read a tool call as a request, validate its arguments and return errors the model can act on
  - Test correct calls, malformed calls, tool errors and timeouts
  - [Lab 2.3: The trip-status service as a tool](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_3_tool_calling.ipynb)
- **Session 4: Workflow or agent**
  - Write a task as a fixed workflow of model and tool steps
  - Write the same task as a model-driven tool loop
  - Choose between them from measured steps, cost and failures
  - [Lab 2.4: Workflow or tool loop](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_4_workflow_agent.ipynb)

### Day 3: Conversations and grounded answers

Slides: https://sdaiaacademy.github.io/ae-203/slides/day3.md

- **Session 1: Conversations the model does not remember**
  - Send again with each call the history the model needs
  - Trim a conversation to a token budget and keep its facts as state
  - Keep each conversation apart in a store keyed by its id
  - [Lab 3.1: A conversation the client keeps](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_1_conversation.ipynb)
- **Session 2: A provided retriever, measured before use**
  - Measure a search with hit at k and mean reciprocal rank
  - Compare the provided keyword, vector and hybrid searches by language
  - Trace each miss to its cause and choose how many passages to send
  - [Lab 3.2: Measuring a provided retriever](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_2_search.ipynb)
- **Session 3: Answers with citations**
  - Give the model passages with stable identifiers
  - Check by code that each citation exists and supports the answer
  - Keep superseded pages from being cited
  - [Lab 3.3: Answers with checked citations](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_3_citations.ipynb)
- **Session 4: Saying the answer is not there**
  - Set an abstention threshold from measured scores
  - Measure abstention and false abstention rates
  - Tell the rider plainly and offer a person
  - [Lab 3.4: Saying the answer is not there](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_4_abstention.ipynb)

### Day 4: Evaluate, choose and ship

Slides: https://sdaiaacademy.github.io/ae-203/slides/day4.md

- **Session 1: A small evaluation set**
  - Write golden cases with code-based checks
  - Report pass rates per category
  - Re-run the set after a change and compare
  - [Lab 4.1: Forty golden cases](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_1_eval_set.ipynb)
- **Session 2: One model grader, checked against labels**
  - Write a binary grader prompt with a parsable verdict
  - Measure agreement and kappa against labels
  - Decide when a model grader can be trusted
  - [Lab 4.2: A faithfulness grader against labels](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_2_grader.ipynb)
- **Session 3: Examples in the prompt, chosen with the evaluation set**
  - Design prompt examples that cover every label and both sides of each exception
  - Score prompt variants on accuracy, parse rate and input tokens
  - Record the chosen variant with its numbers
  - [Lab 4.3: Examples chosen with the evaluation set](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_3_examples.ipynb)
- **Session 4: Packaging the assistant as a service**
  - Wrap the assistant in a web API with a health check
  - Test the service on recorded model responses
  - Report cost per 1,000 requests from measured usage
  - [Lab 4.4: The assistant as a tested web service](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_4_service.ipynb)

### Capstone: Capstone project presentations

Slides: https://sdaiaacademy.github.io/ae-203/slides/capstone.md

## Capstone

An assistant for one of three supplied cases or an approved own case, submitted as a public repository with tests, an evaluation set of at least 40 cases and a README that reports results from two measured runs, cost per 1,000 requests and known limits, followed by an eight-minute defence and four minutes of questions

**What you submit:** A public GitHub repository with the service, its tests, an evaluation set of at least 40 cases with its run logs and commit history, and a README that reports results from two measured runs, cost per 1,000 requests and known limits. Then an eight-minute defence with four minutes of questions: the participant runs the evaluation, explains a failing case the assessor selects, and predicts the result of one new case the assessor adds.

**Rubric:**

- Working service and tests: 25%
- Structured output and tools: 20%
- Grounding and abstention: 20%
- Evaluation: 20%
- Prompt design and stated limits: 15%

## Outcomes

- **LO1** Compare the main model API shapes and identify what changes in code when an application switches provider or moves to a local model, and what the client must send again to keep a conversation, given the same request written for three interfaces and a ten-turn rider conversation (Awareness) Evidence: an annotated comparison table that matches the reference on message structure, tool calls and usage reporting, and the input tokens per turn of a conversation with and without trimming
- **LO2** Implement structured extraction from free-text messages with schema validation, bounded retries and a fallback path, given 300 synthetic Arabic and English rider messages and a target schema (Applied) Evidence: an extraction module with tests and a measured valid-output rate against a stated target
- **LO3** Implement tool calling for two services with typed arguments, argument validation and handling of tool errors, given a synthetic trip-status service and a ticket-creation service (Applied) Evidence: a passing test suite that includes malformed calls, timeouts and tool errors
- **LO4** Implement a grounded answering step that retrieves policy passages, cites them and declines when the corpus holds no answer, given 120 bilingual policy pages and 30 questions the corpus cannot answer (Applied) Evidence: answers whose citations are checked automatically and a measured abstention rate
- **LO5** Prepare a small evaluation set and measure the assistant with code-based checks and one model-graded check validated against labels, given 40 labelled cases across extraction, tool use and grounded answers (Applied) Evidence: an evaluation run with pass rates per category and the grader's agreement with the labels
- **LO6** Choose the examples in a prompt with an evaluation set, covering every label and the exceptions the instructions do not state, given 300 labelled rider messages and six routing desks (Applied) Evidence: a table of prompt variants with accuracy, parse rate and input tokens, and the recorded choice
- **LO7** Build a bilingual assistant service that combines structured extraction, tool calls and grounded answers behind a tested API, given the case corpus and services, a provider-neutral client and a cost limit per 1,000 requests (Performance) Evidence: a locally runnable service whose repository README reports evaluation results and cost from two measured runs

## Tools

- **Language model access:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Provider-neutral client or gateway:** LiteLLM, an OpenAI-compatible local server such as llama.cpp server or Ollama
- **Schema validation and structured output:** Pydantic, Instructor, Outlines
- **Embeddings and vector search:** Sentence Transformers with FAISS, pgvector, Chroma
- **Lexical search:** SQLite full-text search, rank-bm25
- **Web service framework:** FastAPI, Flask
- **Evaluation harness:** pytest with custom assertions, promptfoo, Inspect

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- FN-105 How Machine Learning and Language Models Work
- Calls a web API from Python and handles JSON
- Writes and runs unit tests

## Sources

### Model APIs and clients

- [OpenRouter: API rate limits](https://openrouter.ai/docs/api-reference/limits)
- [OpenRouter: models](https://openrouter.ai/models)
- [OpenRouter: structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs)
- [OpenAI API reference: Chat Completions](https://developers.openai.com/api/reference/resources/chat)
- [OpenAI API reference: Responses](https://developers.openai.com/api/reference/resources/responses)
- [OpenAI: function calling guide](https://developers.openai.com/api/docs/guides/function-calling)
- [OpenAI: structured outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs)
- [OpenAI: conversation state guide](https://developers.openai.com/api/docs/guides/conversation-state)
- [Anthropic API reference: Messages](https://docs.anthropic.com/en/api/messages)
- [Open Responses specification](https://www.openresponses.org/)
- [OpenAI Python library](https://github.com/openai/openai-python)
- [LiteLLM documentation](https://docs.litellm.ai/docs/)
- [Ollama: OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility)
- [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- [Qwen3 open tokenizer (model card)](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Model Context Protocol](https://modelcontextprotocol.io/)

### Libraries used in the labs

- [Pydantic: JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/)
- [rank-bm25](https://github.com/dorianbrown/rank_bm25)
- [FastAPI: testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [promptfoo](https://www.promptfoo.dev/)
- [Inspect](https://inspect.aisi.org.uk/)

### Research

- [Zhao, Wallace, Feng, Klein and Singh: Calibrate Before Use: Improving Few-Shot Performance of Language Models (ICML 2021)](https://arxiv.org/abs/2102.09690)
- [Wei et al.: Chain-of-Thought Prompting Elicits Reasoning in Large Language Models (2022)](https://arxiv.org/abs/2201.11903)
- [Sprague et al.: To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning (ICLR 2025)](https://arxiv.org/abs/2409.12183)
- [Chen et al.: Reasoning Models Don't Always Say What They Think (2025)](https://arxiv.org/abs/2505.05410)
- [OpenAI: Reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices)

### National references

- [Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Data Classification Policy (National Data Management Office)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [Generative AI Guideline for Government](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
- [Generative AI Guideline for Public](https://sdaia.gov.sa/en/SDAIA/about/Files/GenerativeAIPublicEN.pdf)
- [Principles of AI Ethics](https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf)

---

SDAIA Academy · AI Engineering Track · Building Applications on Language Models

Course version 2027.9.0 · engine 1.1.2 · built 2026-12-22 · commit f96696d
