#!/usr/bin/env python3
"""Turn an author's or company's own writing into fine-tuning data. Standard library only.

  python3 training/pairs.py voices/me --out data/        # writes train.jsonl and heldout.jsonl

For each passage, a model writes plain notes of what it says. The training pair is notes -> the passage as the person
wrote it, so the tuned model learns to go from facts to that voice. Uses the same NATURAL_WRITING_* settings as draft.py.
Whole files are held out for testing, so no passage from a test file is ever trained on.
"""
import argparse
import concurrent.futures as cf
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills/natural-writing/scripts"))
import draft  # noqa: E402

NOTES = """List what the passage below says, as plain notes. Keep every fact, number, name, opinion, joke and doubt, in
neutral wording. Do not reuse its distinctive phrasing and do not describe its style. Return only the notes.

<passage>
{}
</passage>"""
TASK = "Write this up in the author's voice, in about {} words.\n\n{}"


def unwrap(para):
    """Undo hard wrapping, so the tuned model doesn't learn it. Lists and deliberately short lines stay as they are."""
    lines = para.split("\n")
    if any(re.match(r"\s*([-*>#|`]|\d+[.)])", x) for x in lines) or any(len(x) < 60 for x in lines[:-1]):
        return para
    return " ".join(x.strip() for x in lines)


def passages(text, low=80, high=350):
    """Join paragraphs into passages of roughly low to high words. Short leftovers join the last passage."""
    out, cur = [], []
    for para in [unwrap(p.strip()) for p in text.split("\n\n") if p.strip()]:
        if cur and len(" ".join(cur + [para]).split()) > high:
            out.append("\n\n".join(cur))
            cur = []
        cur.append(para)
    if cur:
        if out and len(" ".join(cur).split()) < low:
            out[-1] += "\n\n" + "\n\n".join(cur)
        else:
            out.append("\n\n".join(cur))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", default="data")
    ap.add_argument("--heldout", type=float, default=0.2, help="share of files kept for testing")
    ap.add_argument("--model")
    a = ap.parse_args()
    files = sorted(p for p in Path(a.folder).rglob("*") if p.suffix.lower() in (".md", ".txt"))
    if len(files) < 2:
        sys.exit("need at least two files, so one can be held out")
    random.Random(0).shuffle(files)
    cut = min(max(1, round(len(files) * a.heldout)), len(files) - 1)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, group in (("heldout", files[:cut]), ("train", files[cut:])):
        items = [(f, p) for f in group for p in passages(f.read_text(encoding="utf-8").replace("\r\n", "\n"))]
        with cf.ThreadPoolExecutor(4) as pool, open(out / f"{name}.jsonl", "w", encoding="utf-8") as fh:
            jobs = [(p, pool.submit(draft.via_api, NOTES.format(p), a.model)) for _, p in items]
            done = 0
            for passage, job in jobs:
                try:
                    notes = job.result().strip()
                except Exception as e:
                    failed += 1
                    print("skipped a passage:", e, file=sys.stderr)
                    continue
                fh.write(json.dumps({"messages": [
                    {"role": "user", "content": TASK.format(len(passage.split()), notes)},
                    {"role": "assistant", "content": passage}]}, ensure_ascii=False) + "\n")
                done += 1
        print(f"{name}: {done} pairs from {len(group)} files -> {out / (name + '.jsonl')}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
