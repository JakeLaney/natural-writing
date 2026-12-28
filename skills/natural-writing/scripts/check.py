#!/usr/bin/env python3
"""Compare a draft with its brief or original, and point at common tells. Standard library only.

  python3 check.py draft.md [--source brief.md]

Exits 1 when the draft has a number, link or quotation that the source lacks. Names are listed for a look, because
capital letters are a rough guide. A clean result is not a fact check: it can't see an invented feeling, cause, role or
event, and it can't judge whether the writing is good.
"""
import argparse
import re
import statistics
import sys
from pathlib import Path

TELLS = [
    ("sets up a denial to correct it", r"\b(?:not|isn['’]t|wasn['’]t|aren['’]t) (?:just|only|merely|simply|about)\b[^.!?\n]{0,90}"
                                       r"|\b(?:it|this|that)(?:['’]s| is| was) not [^.!?\n]{1,60}[.;,—–-]+ ?(?:it|this|that)(?:['’]s| is| was)\b"
                                       r"|\b(?:it|this|that) (?:isn|wasn)['’]t [^.!?\n]{1,60}[.;,—–-]+ ?(?:it|this|that)(?:['’]s| is| was)\b"),
    ("announces the point", r"\bhere['’]s (?:the thing|the kicker|what|why)\b|\blet['’]s (?:dive|break|unpack|explore)\b"
                            r"|\b(?:it['’]s )?worth noting\b|\b(?:thrilled|excited|delighted) to (?:announce|share|introduce)\b"
                            r"|\bin today['’]s [\w-]+(?: [\w-]+)? (?:world|landscape|era)\b|\bthe (?:best|hard|interesting|surprising) part\?"),
    ("closing lesson or summary", r"^(?:in conclusion|in summary|ultimately|overall|at the end of the day|the takeaway|the lesson)\b"
                                  r"|\bthat['’]s the (?:real|whole)\b|\blet that sink in\b|\band that['’]s (?:what|why|the)\b"),
    ("stock wording", r"\b(?:delv(?:e|es|ing)|tapestry|testament to|seamless(?:ly)?|leverag(?:e|es|ing)|game[- ]chang(?:er|ing)|robust"
                      r"|elevate|unlock(?:s|ing)?|empower(?:s|ing)?|landscape|navigat(?:e|ing) the|pivotal|crucial|underscor(?:e|es|ing)"
                      r"|load[- ]bearing|cutting[- ]edge|supercharg\w+|boasts|foster(?:s|ing)?|nuanced|ever[- ]evolving)\b"),
    ("bold label in a list", r"^\s*(?:[-*]|\d+\.) \*\*[^*\n]+\*\*\s*[:—–-]|^\s*(?:[-*]|\d+\.) \*\*[^*\n]+[:.]\*\*"),
]
SMALL = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}


def prose(text):
    blank = lambda m: "\n" * m.group().count("\n")  # keeps line numbers right
    text = re.sub(r"\A---\n.*?\n---\n", blank, text.replace("\r\n", "\n"), flags=re.S)
    return re.sub(r"```.*?```", blank, text, flags=re.S)


def links(t):
    return {u.rstrip(".,;:)]}>'\"") for u in re.findall(r"https?://[^\s<>\"]+", t)}


def numbers(t):
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"(?m)^\s*\d+[.)] ", "", t)  # list numbering
    found = {n.replace(",", "") for n in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", t)}
    return found, {SMALL[w] for w in re.findall(r"[a-z]+", t.lower()) if w in SMALL}


def quotes(t):
    return {re.sub(r"\W+", " ", q).lower().strip() for q in re.findall(r"[\"“]([^\"“”\n]{12,})[\"”]", t)}


def names(t):
    """Capitalised words that don't start a sentence, a line or a quotation."""
    return {m.removesuffix("'s").removesuffix("’s")
            for m in re.findall(r"(?<=[a-z0-9,;)] )(?!I\b)([A-Z][\w’'-]+)", re.sub(r"https?://\S+", " ", t))}


def compare(draft, src):
    """What the draft added to the source, and what it left out."""
    draft = prose(draft)
    (dn, dw), (sn, sw) = numbers(draft), numbers(src)
    ds, ss = re.sub(r"\W+", " ", draft).lower(), re.sub(r"\W+", " ", src).lower()
    added = {"numbers": dn - sn - sw, "links": links(draft) - links(src),
             "quotations": {q for q in quotes(draft) if q not in ss},
             "names": {n for n in names(draft) if n.lower() not in src.lower()}}
    missing = {"numbers": sn - dn - dw, "links": links(src) - links(draft),
               "quotations": {q for q in quotes(src) if q not in ds},
               "names": {n for n in names(src) if n.lower() not in draft.lower()}}
    return tuple({k: sorted(v) for k, v in side.items() if v} for side in (added, missing))


def tells(draft):
    draft, found = prose(draft), []
    for label, pattern in TELLS:
        for m in re.finditer(pattern, draft, re.I | re.M):
            line = draft.count("\n", 0, m.start()) + 1
            found.append(f"line {line}, {label}: {' '.join(m.group().split())[:80]}")
    words, dashes = len(draft.split()), len(re.findall(r"—| – | -- ", draft))
    if dashes > 1 and dashes / max(words, 1) > 1 / 150:
        found.append(f"{dashes} dashes in {words} words")
    body = " ".join(x for x in draft.splitlines() if not re.match(r"\s*(#|[-*|>]|\d+\.)", x))
    lengths = [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", body) if s.split()]
    if len(lengths) >= 8 and statistics.pstdev(lengths) / statistics.mean(lengths) < 0.35:
        found.append(f"sentences are nearly all the same length (about {statistics.mean(lengths):.0f} words)")
    return found


def show(title, side):
    print(title)
    for kind, items in side.items():
        print(f"  {kind}: " + ", ".join(items))
    if not side:
        print("  nothing")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--source", help="brief or original text to compare against")
    a = ap.parse_args()
    read = lambda p: Path(p).read_text(encoding="utf-8").replace("\r\n", "\n")
    draft, added = read(a.draft), {}
    if a.source:
        added, missing = compare(draft, read(a.source))
        show("In the draft, not in the source", added)
        show("In the source, not in the draft (fine if you meant to leave it out)", missing)
    print("Places to look")
    print("\n".join("  " + t for t in tells(draft)) or "  nothing")
    sys.exit(1 if set(added) - {"names"} else 0)


if __name__ == "__main__":
    main()
