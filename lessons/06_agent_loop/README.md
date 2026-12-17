# Lesson 06: agent loop

## Concept

An agent is a loop: call the model, run the tools it asks for, feed the results back, stop when it answers.

## Walkthrough

`run` repeats up to `max_steps`. The step limit is what keeps a confused model from looping forever; the lesson returns a clear `stopped:` message instead of hanging.

## Run

```
afs run 6 --fake        # scripted, no model needed
afs run 6               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 6
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
