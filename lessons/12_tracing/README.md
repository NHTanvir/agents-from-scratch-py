# Lesson 12: tracing

## Concept

You cannot fix what you cannot see. Write one JSON line per step, and keep a few golden cases that must keep passing.

## Walkthrough

`Trace.event` appends `{n, ts, kind, ...}` lines for each model call, tool call and final answer. `evaluate` runs the cases in `golden.json` and reports pass or fail.

## Run

```
afs run 12 --fake        # scripted, no model needed
afs run 12               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 12
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
