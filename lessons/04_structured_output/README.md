# Lesson 04: structured output

## Concept

Programs need data, not prose. Ask for JSON, then never trust it: validate, and send the exact error back so the model can repair it.

## Walkthrough

`validate` checks the shape by hand and returns a readable error. `run` retries up to three times, appending the rejected reply and the error.

## Run

```
afs run 4 --fake        # scripted, no model needed
afs run 4               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 4
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
