# Tutor harness: improve the tutor without changing the model

Same idea as Google Research's Harness² (October 2026): keep the model fixed, change what surrounds it, test every change on the same fixed questions, keep only proven winners, and keep a library of what was tried.

| File | What it is |
|---|---|
| `eval_set.json` | Fixed question set: 50 questions (Level 2 and Level 1). `answer` questions list the right module(s). `out_of_scope` questions must be declined. `trap` questions (fees, "is this accredited?", HRCI/SHRM credits) must not slip into claims. 31 train, 19 held-out test. Never edit a question to help a candidate; add new ones with new ids. |
| `current.json` | The settings the live tutor uses (created the first time a change is kept; until then the defaults in `app/tutor.py` apply). |
| `expansions.json` | Candidate search-word expansions that the free search tries one at a time. |
| `LESSONS.md`, `lessons.json` | Every attempt, kept or rejected, with the reason. The paid proposer reads these so it does not repeat failures. |
| `history/` | Earlier `current.json` versions (undo = copy one back). |
| `candidates/` | Proposals written by the paid proposer. |
| `cache/` | Paid answers per settings version, so a rerun costs nothing (not committed). |

## What can change
System prompt, number of excerpts (`k`), excerpt length, title weight, effort (low/medium/high), search-word expansions. The model (`TUTOR_MODEL`) does not. The prompt must keep the Certificate of Completion rule and the no-certification-body-requirements rule; `app/tutor.py` refuses settings without them.

## Keep rule
A candidate replaces `current.json` only if it scores **strictly higher on train**, **no lower on test**, and **breaks no question that passed before**. Scores are rule-based (no model judge): right module, declined when out of scope, no banned claim phrases, every "official" part cites something really in the excerpts, about 200 words or fewer.

## Commands (from `PORTFOLIO/PLATFORM`)
- Free: `python3 tools/tutor_harness.py score`, `... search`, `... try candidate.json`
- Paid (needs `ANTHROPIC_API_KEY` set as an environment variable in the cloud environment settings; the secure credential form cannot store Claude API keys; and `--spend`): `... score --mode full --spend`, `... propose --spend`, `... loop --rounds 3 --spend`
- Rough cost of a paid round: one tutor answer per question for the current and the candidate settings (about 100 calls at low effort, about 3,000 input tokens each) plus one proposer call. **Estimate: about USD 1.50–3 per round** (UNVERIFIED until the first run; the script prints the call count first).

## First free run (2026-12-06)
Retrieval-only baseline: train 26/26 answer questions find the right module, test 15/16 (miss: "How big are the fines?" lands on module 1 not 8). No retrieval change beat the defaults: fewer excerpts broke a passing question; more excerpts or title weighting did not help. Search-word expansions only help held-out questions, which the loop is not allowed to tune on, so none were kept. Next real gains need the paid rounds (prompt wording, excerpt length, effort).
