# Lesson 11: errors retries

## Concept

Real tools hang and real servers fail. Put a timeout on tools, retry a few times, and report the failure to the model as text so it can react.

## Walkthrough

`call_tool` runs the tool in a worker with a timeout. `ask` retries model errors with 1 s, 2 s backoff. A tool that never recovers returns `error: tool failed after 3 tries (...)`.

## Run

```
afs run 11 --fake        # scripted, no model needed
afs run 11               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 11
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
