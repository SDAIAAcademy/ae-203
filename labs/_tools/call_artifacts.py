"""The small artifacts of the slides on calls between services: every number on those slides comes from here.

    uv run python _tools/call_artifacts.py        (from labs/)

Two artifacts, each with a slide example and a parallel example for the notes and the practice questions:
  1. a cut-off reply against a request too large for the context window, from the response metadata (Day 1, S2)
  5. what the service answers to a body that is not valid JSON (Day 4, S4), from a real run of FastAPI
(Artifacts 2 to 4, on connections, buffered streams and deadlines, moved out with their slides in 2027.3.0.)

The first artifact uses planned (assumed) values, so the output is the same on every computer. The second runs code,
and its status codes do not depend on the computer either.
"""

import json  # no "from __future__ import annotations": FastAPI must read the handlers' annotations as classes


def show(title: str) -> None:
    print(f"\n=== {title}")


# ------------------------------------------------------------------ 1. cut off or too large
def diagnose(meta: dict, window: int) -> str:
    """Read one response's metadata (Chat Completions names) and say what happened."""
    if meta.get("status") == 400:
        need = meta["input_tokens"] + meta["max_tokens"]
        return (f"request refused: {meta['input_tokens']:,} input + {meta['max_tokens']:,} output allowance = "
                f"{need:,} > {window:,} window; trim the input, retrying the same request fails again")
    if meta["finish_reason"] == "length" and meta["completion_tokens"] >= meta["max_tokens"]:
        return (f"reply cut off: {meta['completion_tokens']} of max_tokens {meta['max_tokens']} used, input "
                f"{meta['prompt_tokens']:,} fits the window; raise max_tokens or ask for less")
    return "complete reply"


WINDOW = 8192  # the context window of the local model in the example, assumed
TRUNC = {
    "slide A (policy summary)": {"status": 200, "finish_reason": "length", "prompt_tokens": 1240,
                                 "completion_tokens": 150, "max_tokens": 150},
    "slide B (long history)": {"status": 400, "input_tokens": 8350, "max_tokens": 400},
    "parallel C (ticket summary)": {"status": 200, "finish_reason": "length", "prompt_tokens": 3105,
                                    "completion_tokens": 256, "max_tokens": 256},
    "parallel D (all passages)": {"status": 400, "input_tokens": 8020, "max_tokens": 256},
    "parallel E (complete)": {"status": 200, "finish_reason": "stop", "prompt_tokens": 2210,
                              "completion_tokens": 88, "max_tokens": 256},
}


# ------------------------------------------------------------------ 5. a body that is not JSON
def malformed_body_run() -> list[dict]:
    from fastapi import FastAPI, Request
    from fastapi.testclient import TestClient
    from pydantic import BaseModel, Field

    class Ask(BaseModel):
        text: str = Field(min_length=1, max_length=2000)
        received: str | None = Field(default=None, pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")  # as in Lab 4.4

    app = FastAPI()

    @app.post("/ask")              # typed: the framework parses and validates before the handler runs
    def ask(req: Ask) -> dict:
        return {"answer": "..."}

    @app.post("/ask-by-hand")      # parses the body by hand: a bad body becomes an unhandled exception
    async def ask_by_hand(request: Request) -> dict:
        body = json.loads(await request.body())
        return {"answer": body["text"]}

    c = TestClient(app, raise_server_exceptions=False)
    bodies = {"missing brace": '{"text": "Was B27 late yesterday?", "received": "2026-11-15"',
              "valid JSON, wrong field": '{"txt": "Was B27 late yesterday?"}',
              "date as 15/11/2026 (parallel)": '{"text": "Was B27 late yesterday?", "received": "15/11/2026"}'}
    rows = []
    for path in ("/ask", "/ask-by-hand"):
        for name, body in bodies.items():
            r = c.post(path, content=body, headers={"Content-Type": "application/json"})
            detail = r.json()["detail"][0] if r.status_code == 422 else None
            rows.append({"endpoint": path, "body": name, "status": r.status_code,
                         "type": detail and detail["type"], "msg": detail and detail["msg"],
                         "field": detail and detail["loc"][-1]})
    return rows


if __name__ == "__main__":
    show("1 · cut off or too large (window %d tokens, assumed)" % WINDOW)
    for name, meta in TRUNC.items():
        print(f"{name:28} {diagnose(meta, WINDOW)}")

    show("5 · a body that is not valid JSON (FastAPI, real run)")
    for r in malformed_body_run():
        print("  ", r)
