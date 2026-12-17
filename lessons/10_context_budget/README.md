# Lesson 10: context budget

## Concept

Context windows are finite. When the history is too long, replace the oldest turns with a short summary instead of failing or silently truncating.

## Walkthrough

`tokens` estimates size (4 characters per token). `fit` keeps the system prompt and the newest messages, summarises the middle with one extra model call, and trims as a last resort so the final prompt never exceeds the budget.

## Run

```
afs run 10 --fake        # scripted, no model needed
afs run 10               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 10
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
