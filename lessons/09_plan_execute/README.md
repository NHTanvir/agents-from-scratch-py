# Lesson 09: plan execute

## Concept

Plan first, then act: one call makes the plan, each step runs on its own, and a last call writes the answer.

## Walkthrough

`parse_plan` rejects anything but 1 to 5 non-empty steps. Each step sees the earlier results in its prompt.

## Run

```
afs run 9 --fake        # scripted, no model needed
afs run 9               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 9
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
