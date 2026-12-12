#!/usr/bin/env python3
"""Check a test JSON file before it goes live.

Usage: python3 tools/validate.py tests/test-002.json [--index] [--strict]
       python3 tools/validate.py results/test-002.json
Exits 1 and lists every problem if the test would break the app or has an ambiguous key.
--index also checks that tests/index.json points at an existing file.
--strict also requires a child-friendly "why" explanation for every question (required for new tests).
A results/test-NNN.json path is checked as a marking file instead.
"""
import json, os, re, sys
from collections import Counter

errs, warns = [], []
STRICT = "--strict" in sys.argv
def err(m): errs.append(m)
def warn(m): warns.append(m)

def words(s):
    return Counter(re.sub(r"[.?!,]", "", s).lower().split())

def check(path):
    try:
        t = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        err(f"cannot parse JSON: {e}"); return
    fid = os.path.splitext(os.path.basename(path))[0]
    for k in ("id", "title", "created", "sections"):
        if k not in t: err(f"missing top-level '{k}'")
    if t.get("id") != fid: err(f"id '{t.get('id')}' must equal file name '{fid}'")
    nums, marks = [], 0
    for s in t.get("sections", []):
        sid, ty = s.get("id"), s.get("type")
        where = f"section {sid}"
        for k in ("id", "title", "type", "inst"):
            if k not in s: err(f"{where}: missing '{k}'")
        if ty == "mcq":
            for it in s.get("items", []):
                nums.append(it["n"]); marks += 1
                o = it.get("o", [])
                if not 3 <= len(o) <= 4: err(f"Q{it['n']}: needs 3-4 options")
                if len(set(o)) != len(o): err(f"Q{it['n']}: duplicate options")
                if not isinstance(it.get("a"), int) or not 0 <= it["a"] < len(o): err(f"Q{it['n']}: 'a' must be a 0-based option index")
                if "____" not in it.get("q", ""): warn(f"Q{it['n']}: question has no ____ blank")
                if not it.get("skill"): err(f"Q{it['n']}: missing skill")
        elif ty == "cloze":
            box, ans = s.get("box", []), s.get("ans", {})
            text = " ".join(s.get("text", []))
            found = re.findall(r"\{(\d+)\}", text)
            if len(set(box)) != len(box): err(f"{where}: duplicate words in box")
            if sorted(found, key=int) != sorted(ans, key=int): err(f"{where}: blanks in text {found} must match ans keys {list(ans)}")
            if Counter(found).most_common(1) and Counter(found).most_common(1)[0][1] > 1: err(f"{where}: a blank number appears twice")
            if len(box) != len(ans) + 2: err(f"{where}: box must have exactly 2 more words than blanks")
            if len(set(ans.values())) != len(ans): err(f"{where}: each box word may be the answer only once")
            for n, a in ans.items():
                if a not in box: err(f"{where}: answer '{a}' for blank {n} is not in the box")
            if not s.get("skill"): err(f"{where}: missing skill")
            nums += [int(n) for n in ans]; marks += len(ans)
        elif ty == "order":
            for it in s.get("items", []):
                nums.append(it["n"]); marks += 1
                tw = Counter(w.lower() for w in it.get("tiles", []))
                if not it.get("acc"): err(f"Q{it['n']}: needs at least one accepted answer")
                for a in it.get("acc", []):
                    if words(a) != tw: err(f"Q{it['n']}: accepted answer '{a}' does not use exactly the tiles")
                    if not a[:1].isupper() or a[-1:] not in ".?!": err(f"Q{it['n']}: '{a}' must start with a capital and end with . ? or !")
        elif ty == "combine":
            for it in s.get("items", []):
                nums.append(it["n"]); marks += 2
                parts = it.get("parts", [])
                if not any(isinstance(p, int) for p in parts): err(f"Q{it['n']}: parts needs at least one numbered blank")
                for a in it.get("acc", []):
                    for p in parts:
                        if isinstance(p, str) and p.lower() not in a.lower(): err(f"Q{it['n']}: accepted '{a}' does not contain given word '{p}'")
                    if a[-1:] not in ".?!": err(f"Q{it['n']}: '{a}' must end with punctuation")
                if not it.get("acc"): err(f"Q{it['n']}: needs accepted answers")
        elif ty == "edit":
            text = " ".join(s.get("text", []))
            marks_ = re.findall(r"\[\[(\d+)\|([^\]]+)\]\]", text)
            ans = s.get("ans", {})
            if sorted(n for n, _ in marks_) != sorted(ans): err(f"{where}: [[n|word]] markers must match ans keys")
            for n, w in marks_:
                a = ans.get(n, {})
                if not a.get("a") or not a.get("skill"): err(f"{where}: ans {n} needs 'a' and 'skill'")
                elif a["a"].lower() == w.lower(): err(f"{where}: item {n} answer equals the wrong word")
            nums += [int(n) for n in ans]; marks += len(ans)
        elif ty == "comp":
            if not s.get("text"): err(f"{where}: missing passage text")
            for it in s.get("items", []):
                nums.append(it["n"]); marks += 1
                k = it.get("k")
                if k == "tick":
                    if not 0 <= it.get("a", -1) < len(it.get("o", [])): err(f"Q{it['n']}: bad 'a'")
                elif k == "text":
                    if not it.get("exp"): err(f"Q{it['n']}: text question needs 'exp'")
                elif k == "seq":
                    ev, a = it.get("ev", []), it.get("a", [])
                    if sorted(a) != [str(i + 1) for i in range(len(ev))]: err(f"Q{it['n']}: 'a' must be a permutation of \"1\"..\"{len(ev)}\" as strings")
                else:
                    err(f"Q{it['n']}: comp item k must be tick, text or seq")
        else:
            err(f"{where}: unknown type '{ty}'")
    if STRICT:
        for s in t.get("sections", []):
            if s.get("type") == "cloze":
                miss = [n for n in s.get("ans", {}) if not (s.get("why") or {}).get(n)]
            elif s.get("type") == "edit":
                miss = [n for n, a in s.get("ans", {}).items() if not a.get("why")]
            else:
                miss = [it["n"] for it in s.get("items", []) if not it.get("why")]
            if miss: err(f"section {s.get('id')}: missing 'why' for {miss}")
    if sorted(nums) != list(range(1, len(nums) + 1)): err(f"question numbers must run 1..{len(nums)} with no gaps or repeats (got {sorted(nums)})")
    if marks != 40: warn(f"total marks = {marks} (expected 40)")
    print(f"{path}: {len(nums)} questions, {marks} marks")

def check_index():
    try:
        ix = json.load(open("tests/index.json"))
    except Exception as e:
        err(f"tests/index.json: {e}"); return
    if not os.path.exists(os.path.join("tests", ix.get("latest", ""))): err("tests/index.json 'latest' points at a missing file")
    if ix.get("latest") not in [x.get("file") for x in ix.get("tests", [])]: err("tests/index.json: 'latest' must also be listed in 'tests'")

def check_results(path):
    try:
        r = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        err(f"cannot parse JSON: {e}"); return
    fid = os.path.splitext(os.path.basename(path))[0]
    for k in ("test", "issue", "date", "total", "max", "sections", "message", "lost"):
        if k not in r: err(f"missing '{k}'")
    if r.get("test") != fid: err("'test' must equal the file name")
    tp = os.path.join("tests", fid + ".json")
    if not os.path.exists(tp): err(f"no test file {tp}"); return
    t = json.load(open(tp, encoding="utf-8"))
    mx = {}
    for s in t["sections"]:
        if s["type"] in ("cloze", "edit"): mx.update({str(n): 1 for n in s["ans"]})
        else: mx.update({str(it["n"]): 2 if s["type"] == "combine" else 1 for it in s["items"]})
    lost = 0
    for n, v in r.get("lost", {}).items():
        if n not in mx: err(f"lost: no question {n}"); continue
        if v.get("max") != mx[n]: err(f"lost {n}: max must be {mx[n]}")
        if not 0 <= v.get("got", -1) < mx[n]: err(f"lost {n}: got must be 0..{mx[n]-1}")
        if not v.get("note"): err(f"lost {n}: needs a note")
        lost += v.get("max", 0) - v.get("got", 0)
    if r.get("total") != 40 - lost: err(f"total {r.get('total')} != 40 minus lost marks ({40 - lost})")
    print(f"{path}: {r.get('total')}/40, {len(r.get('lost', {}))} questions with lost marks")

for a in sys.argv[1:]:
    if a == "--index": check_index()
    elif a == "--strict": pass
    elif os.path.basename(os.path.dirname(os.path.abspath(a))) == "results": check_results(a)
    else: check(a)
for w in warns: print("WARNING:", w)
for e in errs: print("ERROR:", e)
print("OK" if not errs else f"FAILED with {len(errs)} error(s)")
sys.exit(1 if errs else 0)
