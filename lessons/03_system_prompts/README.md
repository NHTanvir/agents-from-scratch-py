# Lesson 03: system prompts

## Concept

The first message, role `system`, tells the model who it is and how to answer. It is the cheapest way to change behaviour.

## Walkthrough

`SYSTEM` goes first, then the user message. Change the constant and rerun to see the style change.

## Run

```
afs run 3 --fake        # scripted, no model needed
afs run 3               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 3
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
