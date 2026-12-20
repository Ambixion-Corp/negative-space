# Working on NegativeSpace (Team Guide)

## 1. First-time setup

Follow [Set up in the README](README.md#set-up), then run the tests:

```bash
python3 -m unittest discover -s tests
```

Read [the master document](technical/NegativeSpace_v2_Master_Document.md) first. It's the source of truth for what we're building. [The build plan](technical/BUILD_PLAN.md) shows what is done and what is next. Ignore `archive/`: it describes an idea we dropped.

## 2. Branching rules

- `main` must always be demo-ready. **Nobody pushes directly to `main`.**
- Use one branch per task:
  - `feat/<short-name>`: new functionality (e.g. `feat/gemini-judge`)
  - `fix/<short-name>`: bug fixes
  - `docs/<short-name>`: pitch deck, docs, application text
  - `data/<short-name>`: benchmark questions or the regulatory corpus
- Open a Pull Request into `main`. **At least 1 teammate approves** and the tests pass before merging. GitHub runs the tests on every pull request but does not block a merge, so check before you click.

```bash
git checkout main
git pull
git checkout -b feat/my-task
# ...work...
git add .
git commit -m "feat: short description"
git push -u origin feat/my-task
# then open a Pull Request on GitHub
```

## 3. Ground rules

- **Real numbers only.** Any metric in the demo, deck or application must come from a real, reproducible run. If it's an estimate, label it as one.
- **Never tune on the held-out set.** `Q26`–`Q50` in `data/india_50q_benchmark.json` are for the gate and the final proof only. The code uses 13 of them for the gate and keeps 12 for one final proof, so don't run `proof` or `compare --final` until the team agrees.
- **No secrets in Git.** API keys go in `.env` (already ignored) or Google Secret Manager.
- **New documents go in the index.** Add them to `FOLDER_INDEX.md`; a test fails if one is missing or a link is broken.
- **Binary files (pptx/docx/pdf) can't be merged.** Announce in team chat before you edit one, then push as soon as you're done.

## 4. Who owns what

Proposed from the roster roles. Change this table if the team agrees something else.

| Area | Owner | GitHub |
| :--- | :--- | :--- |
| Agent loop & gate | Aashim | `aashim0821` |
| Benchmark questions, Arabic check, checking the judge by hand | Navin | `navinkumarrai` |
| Hosting on Google Cloud & results page | Purvansh | `purvanshjoshi` |
| DSPy comparison & evaluation | Archit | needs adding |
| Outreach, customer interviews & pilots | Andy | needs adding |
| Pitch deck & video | Andy and Aashim | |
