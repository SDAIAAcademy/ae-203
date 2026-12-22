<!-- academy:title -->
# Building Applications on Language Models

بناء التطبيقات القائمة على النماذج اللغوية

AI Engineering Track · SDAIA Academy · AE-203 · Level 200

Build a tested bilingual assistant service on any language model: typed outputs, tools, conversations, grounded answers and evaluation

Participants build a bilingual rider assistant for a fictional transit authority on top of any language model, hosted or open-weight. They call models through a provider-neutral interface with timeouts, retries and a fallback, extract validated structured data from rider messages, add tool calls to a synthetic trip-status service, keep conversations on the client, ground answers in a policy corpus with citations and abstention, write a small evaluation set and choose the examples in a prompt with it. The result is a small tested web service.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with a short revision list before Day 1 and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/ae-203/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Compare the main model API shapes and identify what changes in code when an application switches provider or moves to a local model, and what the client must send again to keep a conversation, given the same request written for three interfaces and a ten-turn rider conversation | Awareness | an annotated comparison table that matches the reference on message structure, tool calls and usage reporting, and the input tokens per turn of a conversation with and without trimming |
| LO2 | Implement structured extraction from free-text messages with schema validation, bounded retries and a fallback path, given 300 synthetic Arabic and English rider messages and a target schema | Applied | an extraction module with tests and a measured valid-output rate against a stated target |
| LO3 | Implement tool calling for two services with typed arguments, argument validation and handling of tool errors, given a synthetic trip-status service and a ticket-creation service | Applied | a passing test suite that includes malformed calls, timeouts and tool errors |
| LO4 | Implement a grounded answering step that retrieves policy passages, cites them and declines when the corpus holds no answer, given 120 bilingual policy pages and 30 questions the corpus cannot answer | Applied | answers whose citations are checked automatically and a measured abstention rate |
| LO5 | Prepare a small evaluation set and measure the assistant with code-based checks and one model-graded check validated against labels, given 40 labelled cases across extraction, tool use and grounded answers | Applied | an evaluation run with pass rates per category and the grader's agreement with the labels |
| LO6 | Choose the examples in a prompt with an evaluation set, covering every label and the exceptions the instructions do not state, given 300 labelled rider messages and six routing desks | Applied | a table of prompt variants with accuracy, parse rate and input tokens, and the recorded choice |
| LO7 | Build a bilingual assistant service that combines structured extraction, tool calls and grounded answers behind a tested API, given the case corpus and services, a provider-neutral client and a cost limit per 1,000 requests | Performance | a locally runnable service whose repository README reports evaluation results and cost from two measured runs |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Calling models well | Tokens, context and cost; Three API shapes, one interface; Prompts as versioned code; Timeouts, retries and a fallback on one call | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Structured data and tools | Schemas for model output; Validation, retry and fallback; Tool calling; Workflow or agent | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Conversations and grounded answers | Conversations the model does not remember; A provided retriever, measured before use; Answers with citations; Saying the answer is not there | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Evaluate, choose and ship | A small evaluation set; One model grader, checked against labels; Examples in the prompt, chosen with the evaluation set; Packaging the assistant as a service | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

The case organisation is a public transport authority in a fictional city (هيئة للنقل العام في مدينة خيالية), with four metro lines and eight bus routes, a trip-status service, a ticket service and 60 policies published in Arabic and English. Participants build its rider assistant (المساعد الذكي للركاب), one piece per lab: what a request costs, one client for hosted and local models, versioned instructions, retries, typed extraction from 300 rider messages, tool calls, conversations kept by the client, grounded answers with citations and abstention, an evaluation set with a validated grader, prompt examples chosen on that set, and a tested web service.

All data is synthetic and generated with a fixed seed by `labs/prepare_data.py`: the messages carry fake names, phone numbers and identity numbers so that the reference assistant's checks have something to catch, one policy page is superseded, and one carries a planted instruction for "automated assistants". `labs/README.md` lists every file.

## How the course runs

- **Before Day 1:** revise four things: calling a web API from Python, reading and writing JSON (FN-101), writing and running a unit test (FN-102), and tokens and the context window (FN-105). Set up the labs with the Quick start in [`labs/README.md`](labs/README.md) and run the first cell of Lab 1.1. The [practice questions](https://sdaiaacademy.github.io/ae-203/practice.html) are a self-check; they carry no marks.
- **Teaching days:** four days of four sessions; every session ends in a 25-minute lab on the case. Each lab starts from a supplied reference state and has a solution, so no lab depends on another.
- **Capstone day:** the defence of the capstone repository.
- **Follow-up task (tracked):** the evaluation set extended to 80 cases and re-run after one change of model.

**Assessment.** The capstone repository on the five-criterion rubric: 75%. The live defence, in which the participant runs the evaluation and explains a failing case the assessor selects: 25%. Passing takes 70% overall, with at least 60% on the capstone rubric. Evaluation run logs with timestamps and the commit history show the work is the participant's own; in the defence the assessor adds one new test case, and the participant predicts the result and then checks it.

**AI policy.** No AI assistance in the first attempt at the schema and tool-calling labs. In the other labs the course assistant hints and explains but does not write the module. Any AI assistance is allowed in the capstone, which the participant defends live.

**Responsible use.** Rider messages carry lettered Arabic placeholder names (the "so-and-so", such as Fulana-C Al-Fulani-C), synthetic phone numbers and identity numbers, so the reference assistant's provided checks mask personal data before it reaches a model or a log (AE-207 teaches those checks), and participants use the national data classification levels to decide which content may go to a hosted model and which must stay on a local one. Answers the corpus cannot support are declined, and the service tells riders they are talking to an AI assistant, as the SDAIA generative AI guidelines expect.

<!-- academy:labs -->
## Labs

Every lab is a notebook in `labs/`. Open it in Google Colab from the course page, or run it locally with `uv`. Exercises raise `NotImplementedError` until they are done; the reference versions are in `labs/solutions/`.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Tokens and cost for 10,000 messages | [`D1_1_tokens_cost.ipynb`](labs/D1_1_tokens_cost.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_1_tokens_cost.ipynb) |
| 1.2 | Day 1 · Session 2 | One request, three shapes, one client | [`D1_2_three_shapes.ipynb`](labs/D1_2_three_shapes.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_2_three_shapes.ipynb) |
| 1.3 | Day 1 · Session 3 | The assistant's instructions as a versioned template | [`D1_3_prompt_versions.ipynb`](labs/D1_3_prompt_versions.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_3_prompt_versions.ipynb) |
| 1.4 | Day 1 · Session 4 | Timeouts, retries and a fallback on one call | [`D1_4_retries.ipynb`](labs/D1_4_retries.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D1_4_retries.ipynb) |
| 2.1 | Day 2 · Session 1 | Route, date and complaint type as a typed object | [`D2_1_schemas.ipynb`](labs/D2_1_schemas.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_1_schemas.ipynb) |
| 2.2 | Day 2 · Session 2 | Repair, cap and a human queue | [`D2_2_repair_fallback.ipynb`](labs/D2_2_repair_fallback.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_2_repair_fallback.ipynb) |
| 2.3 | Day 2 · Session 3 | The trip-status service as a tool | [`D2_3_tool_calling.ipynb`](labs/D2_3_tool_calling.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_3_tool_calling.ipynb) |
| 2.4 | Day 2 · Session 4 | Workflow or tool loop | [`D2_4_workflow_agent.ipynb`](labs/D2_4_workflow_agent.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D2_4_workflow_agent.ipynb) |
| 3.1 | Day 3 · Session 1 | A conversation the client keeps | [`D3_1_conversation.ipynb`](labs/D3_1_conversation.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_1_conversation.ipynb) |
| 3.2 | Day 3 · Session 2 | Measuring a provided retriever | [`D3_2_search.ipynb`](labs/D3_2_search.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_2_search.ipynb) |
| 3.3 | Day 3 · Session 3 | Answers with checked citations | [`D3_3_citations.ipynb`](labs/D3_3_citations.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_3_citations.ipynb) |
| 3.4 | Day 3 · Session 4 | Saying the answer is not there | [`D3_4_abstention.ipynb`](labs/D3_4_abstention.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D3_4_abstention.ipynb) |
| 4.1 | Day 4 · Session 1 | Forty golden cases | [`D4_1_eval_set.ipynb`](labs/D4_1_eval_set.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_1_eval_set.ipynb) |
| 4.2 | Day 4 · Session 2 | A faithfulness grader against labels | [`D4_2_grader.ipynb`](labs/D4_2_grader.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_2_grader.ipynb) |
| 4.3 | Day 4 · Session 3 | Examples chosen with the evaluation set | [`D4_3_examples.ipynb`](labs/D4_3_examples.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_3_examples.ipynb) |
| 4.4 | Day 4 · Session 4 | The assistant as a tested web service | [`D4_4_service.ipynb`](labs/D4_4_service.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-203/blob/main/labs/D4_4_service.ipynb) |
<!-- /academy:labs -->

## Capstone

An assistant for one of three supplied cases or an approved own case, submitted as a public repository with tests, an evaluation set of at least 40 cases and a README that reports results from two measured runs, cost per 1,000 requests and known limits, followed by an eight-minute defence and four minutes of questions

**Submission:** a public GitHub repository with the service, its tests, an evaluation set of at least 40 cases with its run logs and commit history, and a README that reports results from two measured runs, cost per 1,000 requests and known limits. Then an eight-minute defence with four minutes of questions: the participant runs the evaluation, explains a failing case the assessor selects, and predicts the result of one new case the assessor adds.

The three supplied cases, all on the transport authority's data, and the starter are in `labs/capstone/`. Rubric: working service and tests 25, structured output and tools 20, grounding and abstention 20, evaluation 20, prompt design and stated limits 15.

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- FN-105 How Machine Learning and Language Models Work
- Calls a web API from Python and handles JSON
- Writes and runs unit tests

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Language model access:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Provider-neutral client or gateway:** LiteLLM, an OpenAI-compatible local server such as llama.cpp server or Ollama
- **Schema validation and structured output:** Pydantic, Instructor, Outlines
- **Embeddings and vector search:** Sentence Transformers with FAISS, pgvector, Chroma
- **Lexical search:** SQLite full-text search, rank-bm25
- **Web service framework:** FastAPI, Flask
- **Evaluation harness:** pytest with custom assertions, promptfoo, Inspect
<!-- /academy:tools -->

<!-- academy:sources -->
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
<!-- /academy:sources -->

### National references

- Personal Data Protection Law and its implementing regulations: https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf
- NDMO Data Classification Policy: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf
- SDAIA Generative AI Guidelines: https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf (for government) and https://sdaia.gov.sa/en/SDAIA/about/Files/GenerativeAIPublicEN.pdf (for the public)
- SDAIA AI Ethics Principles: https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf
