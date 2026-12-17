# agents-from-scratch-py: build an AI agent from scratch in Python, every lesson tested

```
uvx agents-from-scratch-py run 1 --fake     # lesson 1 in seconds, no model, no download   (also: afs)
afs list
afs run 8                                   # lesson 8 against your own model server
afs test 8
```

Point it at any OpenAI-compatible server with `LLM_BASE_URL` (default `http://localhost:11434/v1`, Ollama), `LLM_MODEL` and `LLM_API_KEY`: Ollama, LM Studio, llama-server, vLLM or a hosted API. Python standard library only; one ~150-line client (`llm.py`), no native bindings.

| # | Lesson | What it proves |
|---|---|---|
| 01 | raw chat call | one HTTP request is a model call |
| 02 | streaming | chunks as they are generated |
| 03 | system prompts | the first message steers everything |
| 04 | structured output | validate, send the error back, retry |
| 05 | tools | native tool calls, with a text fallback |
| 06 | agent loop | tools until an answer, with a step limit |
| 07 | memory | SQLite facts that survive a run |
| 08 | ReAct | Thought/Action/Observation with a stop sequence and a strict parser |
| 09 | plan then execute | plan, one call per step, summary |
| 10 | context budget | summarise old turns, never exceed the budget |
| 11 | errors and retries | tool timeouts, model retries with backoff |
| 12 | tracing and evals | JSONL trace, golden cases |

Every lesson is one file (`agent.py`, at most 120 lines) with `run(task, llm=chat, max_steps=8)`, a README, a `script.json` and a `test_agent.py`. A scripted fake model drives the tests, so CI proves each lesson still does what its text says; the fake fails loudly on any request the script did not expect.

**Glossary.** *Message*: `{role, content}`. *Tool call*: the model asking your code to run a function. *Stop sequence*: text at which the server stops generating. *Context window*: how much text the model can read at once. *Golden case*: a task whose answer must keep containing a given phrase.

## Limits

- No lesson has been run against a live model yet; they pass on the scripted fake backend only.
- No in-process inference, RAG, multi-agent or MCP lessons, and no tree/graph-of-thought lessons.

MIT licensed.
