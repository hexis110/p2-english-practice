# P2 English Practice

A Primary 2 English practice test (40 marks, 45 minutes) that runs in the browser, laid out like a Singapore tuition-centre paper. It covers grammar and vocabulary MCQ, preposition and vocabulary cloze, word order, sentence combining, editing and comprehension.

- Answers save in the browser on the device being used.
- When the test is finished, the parent screen auto-marks the objective items and builds a "marking pack" to paste into an AI, which marks the open-ended answers.

Live: https://hexis110.github.io/p2-english-practice/

Also here: **P3 Arcade** (times tables Learn mode, Times Tables Rush, Science Sort) at https://hexis110.github.io/p2-english-practice/arcade/. It is a separate single-page app in `arcade/index.html` and keeps its progress in the browser on the device being used.

## How it works

- `tests/` holds one JSON file per test. `tests/index.json` names the latest test, and the app always loads that one.
- When a test is finished, the child can open **See the right answers**. Opening it locks her answers. She sees each question with a green or red mark, the right answer and a short *why*. Once the weekly marker has run, the screen also shows her final mark and the marker's notes. Past tests are listed on the start screen.
- The parent screen's **Send results to GitHub** button opens a prefilled issue.
- A weekly agent (see `AGENT.md`) marks new results, writes them to `results/`, updates `progress.md`, writes the next test, checks it with `tools/validate.py`, and pushes it.
