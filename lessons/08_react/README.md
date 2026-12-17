# Lesson 08: react

## Concept

ReAct writes the reasoning in the open: Thought, Action, Action Input, then an Observation that your code supplies.

## Walkthrough

The model is called with `stop=["Observation:"]` so it cannot invent the result. A strict parser accepts only the exact format; anything else gets a `Format error:` message back. The test checks several full cycles.

## Run

```
afs run 8 --fake        # scripted, no model needed
afs run 8               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 8
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
