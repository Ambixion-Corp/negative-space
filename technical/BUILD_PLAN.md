# Prototype build plan (Dubai, Best Youth AI Agent)

Written 19 Dec 2026. Owners are proposals from the roster roles, not yet agreed with the team.

## What we will show in January

An agent that takes a company's document assistant, tests it, works out why answers fail, tries a settings change, and keeps it only if held-back questions prove it helps and nothing breaks.

## Steps

| # | Step | Done when | Proposed owner | Status |
| :-- | :--- | :--- | :--- | :--- |
| 1 | Core loop, gate, version history, rollback, gap report | Runs end to end with tests | Aashim | Built, offline mode only |
| 2 | Gemini answers, search and judge | Full run on the real API | Aashim | Code written, never run against the real API |
| 3 | Check the judge | Someone grades 20 answers by hand; we report how often Gemini agrees | Navin | Not started |
| 4 | English + Arabic check | 10 paired questions run on Gemini; Arabic wording checked by an Arabic reader | Navin | Questions drafted, unchecked |
| 5 | DSPy comparison | Default, DSPy, ours without gate and ours with gate, on the same questions and scoring | Archit | Code written and tested with a fake model; needs the key for real numbers |
| 6 | UAE documents and 50 new questions | Official UAE sources with page references, plus one outdated circular | Navin | Drafted: 7 documents, 50 questions, `--corpus uae`. Page checks and a real outdated circular still needed, see [`UAE_CORPUS.md`](UAE_CORPUS.md) |
| 7 | Web page and Cloud Run hosting | Live before/after, gate log, history, gap report | Purvansh | Local results page built; hosting not started |
| 8 | Pilot company, deck, 3-minute video | One real assistant tested; video shows a real run | Andy, Aashim | Not started |
| 9 | Web search | Finds its own sites, reads up to 5, shows quotes and says if they agree | Navin | First version, not yet agreed with the team |

Steps 3 to 8 can start in parallel once step 2 has run, except 8's video, which needs 7.

## Rules the code enforces

- **Three question sets.** 25 tuning questions, 13 gate questions, 12 proof questions. The last two come from the locked Q26-Q50. Proof questions are for one final before/after, because the gate set gets reused each time a change is tested.
- **Verdicts.** Verified: fixed something, broke nothing. Wrong: broke at least as much as it fixed. Disputed: no change, or a net gain that also broke something. Only Verified goes live.
- **History.** Every attempt is one line in `runs/<mode>/history.jsonl`, including the failures. Each line carries a checksum of the one before it.

## First offline run (19 Dec 2026)

Keyword search that quotes the documents, with no AI model. These numbers show the loop works. They are not product results.

| Change | Gate before | Gate after | Fixed | Broke | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Refuse when confidence is low | 10/13 | 11/13 | 2 | 1 | Disputed |
| Ignore superseded documents | 10/13 | 11/13 | 1 | 0 | Verified, live |
| Refuse when confidence is low, retried on the new version | 11/13 | 11/13 | 2 | 2 | Wrong |
| Retrieve one passage instead of three (our deliberate bad change) | 11/13 | 10/13 | 0 | 1 | Wrong |

## Known limits

- 13 gate questions is too few. One fixed question passes the gate but could be luck (p = 1.0 in the run above). We need about 200 questions before quoting an accuracy gain.
- The demo documents are our own condensed versions of the laws. They need checking against the official texts before anyone relies on an answer.
- If DSPy matches us with equal effort, the roster notes say we change the pitch to a UAE business compliance agent.
