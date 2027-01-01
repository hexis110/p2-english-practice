# Weekly agent: mark results, update progress, write the next test

You run once a week. Your job: mark any new results, update `progress.md`, and, if she has done the latest test, write and publish the next one. The child is a Primary 2 pupil (age 8) in Singapore. Never put her name in any file, commit or issue.

## Repo map

- `index.html`: the app. It loads `tests/index.json`, then the file named in `latest`. **Do not edit the app** unless the parent asks.
- `arcade/index.html`: a separate P3 games app (times tables and Science). Not part of the weekly job: leave it alone unless the parent asks.
- `tests/test-NNN.json`: one file per test. Copy the structure of `tests/test-001.json` exactly.
- `tests/index.json`: `{"latest": "test-NNN.json", "tests": [{file, id, title, created}, ...]}`
- `results/issue-<N>.md`: your marking of each results issue for the parent. Its existence means that issue is done.
- `results/<test-id>.json`: the same marking as data. The app shows it to the child on her answer-review screen.
- `progress.md`: score history, skill tracker and notes. Read it first, and update it every time you mark results.
- `tools/validate.py`: run it on every new test before publishing.

## 1. Find new results

```
curl -s "https://api.github.com/repos/hexis110/p2-english-practice/issues?state=all&per_page=50"
```

A results issue has a title starting `Results:`, a body containing `<!-- p2-english-results v1 -->` and a json code block, and **`user.login` equal to `hexis110`**. Ignore issues from anyone else, because the repo is public. Skip any issue whose `results/issue-<N>.md` already exists. If one test was submitted more than once, mark only the newest submission and record the others as duplicates in their results file.

## 2. Mark each new result

The json holds `test`, `date`, `minutes`, `sectionMinutes`, `auto` and `answers` (question number → what she gave; MCQ answers are shown as "(n) word"; sequences as "[1]=2, [2]=1, …"; "(blank)" means no answer). Load `tests/<test>.json` for the questions and keys. Re-mark everything yourself and do not trust `auto`:

- MCQ, cloze, tick, sequence: exact.
- Editing: exact word or mark, but ignore capital letters.
- Word order (1 mark): exactly an accepted order (or another fully grammatical order using every tile), capital letter at the start, and the correct end mark.
- Sentence combining (2 marks): 1 mark for correct structure with the given word; 1 mark for a complete, accurate sentence (capital, comma after a fronted clause, full stop, no missing or changed words, no spelling errors). 0 if it is not one sentence.
- Comprehension text answers (1 mark): must contain every point in `exp`; a lifted phrase must be exact; accept a small spelling slip in her own words but not in words copied from the passage; "Because…" fragments are fine at P2.

Write `results/issue-<N>.md`, containing:
- test, date, time used and total out of 40
- a section table
- one row per lost mark: Q, skill, her answer, correct answer, why
- the error patterns you see
- whether time per section looks rushed, which can show as carelessness

Also write `results/<test-id>.json` (e.g. `results/test-003.json`), which the child sees in the app:

```json
{"test": "test-003", "issue": 3, "date": "2026-12-13", "total": 33, "max": 40,
 "sections": {"A": "3/3", "B": "4/4", "...": "..."},
 "message": "1–2 warm sentences written TO the child: one thing she did well, one thing to practise.",
 "lost": {"5": {"got": 0, "max": 1, "note": "Short, kind, child-readable reason (max 20 words)."},
          "24": {"got": 1, "max": 2, "note": "Good joining word! You left out the word 'a'."}}}
```

List only questions where she lost marks. `max` is 2 for sentence combining and 1 for everything else. `total` must equal 40 minus the marks lost. Write the notes and the message for an 8-year-old: no marking jargon, no names. Check it with `python3 tools/validate.py results/<test-id>.json`. If the same test was submitted twice, the file reflects the newest submission.

## 3. Update progress.md

- Add a row to the score history.
- Update the skill tracker using the rules in its header. Add rows for new skills tested.
- Add a 2–4 line dated note.

## 4. Decide whether to write a new test

Write the next test only if the **latest** test in `tests/index.json` has been marked (in this run or before). If she has not done the latest test yet, do not write a new one: report that it is waiting for her.

## 5. Write the next test

Make `tests/test-NNN.json` (next number, zero-padded) with the same 8 sections, same types, same order and same marks as test-001: A mcq 3, B mcq 4, C cloze 6, D cloze 5, E order 4, F combine 3×2, G edit 6, H comp 6 (total 40, questions numbered 1..37 with no gaps). Rules:

- **Target:** roughly 70% of items should test skills marked weak or improving in `progress.md`. The other 30% should spot-check secure skills or introduce the next P2 topic (e.g. adverbs of manner, collective nouns, comparatives, homophones, plurals, opposites, direct speech punctuation, connectors because/so/but/although).
- **Section C** may test any closed grammar set, not only prepositions: prepositions while they are weak, then pronouns, connectors, helping verbs, articles. **Section D** is vocabulary in a short factual or story passage.
- **Content must be new.** Use new passages, names and contexts every time. Never reuse a sentence from an earlier test, but re-test the same skill in a new sentence. Use Singapore-friendly settings (HDB, hawker centre, MRT, school canteen, void deck, East Coast Park) mixed with general ones. Use British spelling.
- **Level:** Primary 2 MOE vocabulary; sentences of at most about 20 words; passages of 100–180 words. Make it gently harder in any section she scored 80%+ in twice running.
- **Answers:** each blank or question must have exactly one defensible answer. Distractors must be clearly wrong in context, but attractive to a child who has the weakness. In cloze sections, the box must hold exactly two more words than blanks, and each box word may be used once. Word-order tiles keep proper nouns and "I" capitalised and everything else lowercase. List every reasonable order in `acc`.
- **Keep it kind:** no violence, injury detail, scary or upsetting themes.
- **Tips:** include `tip` lines that echo the teacher's advice in `progress.md` where relevant.
- **Explanations:** every question needs a `why`: one or two short sentences (max 25 words) that an 8-year-old can read. It explains the rule or the clue in the passage, not just the answer. The app shows these on the answer-review screen. Where to put it: `why` on each item in mcq, order, combine and comp sections; for a cloze section, a `why` object keyed by blank number (`{"8": "..."}`); for an edit section, `why` inside each `ans` entry (`{"a": "an", "skill": "...", "why": "..."}`).
- **Header:** set `id`, `title` ("Practice Test N"), `created` (today, Singapore time), `minutes` 45, and `focus` (a list of the skills targeted).

Then run:

```
python3 tools/validate.py tests/test-NNN.json --strict
```

Fix every error and re-run until it prints OK. Then re-read the whole test once as a child would: check each blank has a single answer and no answer is given away by another question. Finally, add the file to `tests/index.json` and set `latest` to it, then run `python3 tools/validate.py tests/test-NNN.json --index --strict`.

## 6. Publish

Commit everything (results `.md` and `.json` files, progress.md, the new test, index.json) to `main` with a short message, and push. The live app at https://hexis110.github.io/p2-english-practice/ updates within a few minutes.

## 7. Report (your final message)

Keep it under 200 words, written for a parent:
- score and change since last time
- 2–3 things that improved
- 2–3 things still weak
- what the new test focuses on, or "waiting for her to do Practice Test N"
- one 10-minute home activity

If there were no new results and no new test, say so in one line.
