#!/usr/bin/env python3
"""Does a draft made with voice samples come out closer to the real author than a plain prompt? Standard library only.

  python3 evals/voice_test.py WORKDIR [SEED]   # needs the NATURAL_WRITING_* settings; about 280 short model calls
  python3 evals/voice_test.py --pool DIR DIR.. # combine finished runs that used different seeds

Data: Hacker News comments from 2014-2021, before ChatGPT. For each author the comments are split, by thread, into voice
samples (shown to the model), held-out comments (what gets rewritten) and reference text (used only for scoring).
Each held-out comment is reduced to neutral notes, and three arms write it up from the same notes with the same model:
  plain     a one-line prompt
  no_voice  draft.py without samples
  voice     draft.py with the author's samples
Score: which of the authors' reference text is each result closest to, by character n-grams? Chance is 1 in 10.

Pass mark, fixed before the first run: voice picks the right author more often than plain with p < 0.05 (sign-flip test
over authors), and does not have more unsupported claims per piece than plain.
"""
import collections, concurrent.futures as cf, html, json, math, random, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "skills/natural-writing/scripts"), str(ROOT / "training")]
import draft, pairs  # noqa: E402

AUTHORS, HELD, SAMPLES = 10, 4, 10
POOL = sys.argv[1] == "--pool"
R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 and not POOL else 20261228)
W = Path(sys.argv[1])
if not POOL:
    W.mkdir(parents=True, exist_ok=True)


def cached(name, make):
    p = W / f"{name}.json"
    if not p.exists():
        p.write_text(json.dumps(make(), ensure_ascii=False, indent=1))
    return json.loads(p.read_text())


def hn(**q):
    with urllib.request.urlopen("https://hn.algolia.com/api/v1/search_by_date?" + urllib.parse.urlencode(q), timeout=60) as r:
        return json.load(r)["hits"]


def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<p>", "\n\n", t or "")))
    return "\n\n".join(p.strip() for p in t.split("\n\n") if p.strip() and not p.strip().startswith(">"))


def ok(t):
    return 80 <= len(t.split()) <= 260 and "http" not in t and "```" not in t


def collect():
    seen, out = set(), []
    while len(out) < AUTHORS:
        t = R.randint(1400000000, 1630000000)
        for h in hn(tags="comment", numericFilters=f"created_at_i>{t},created_at_i<{t + 7200}", hitsPerPage=50):
            a = h["author"]
            if a in seen or not ok(clean(h["comment_text"])):
                continue
            seen.add(a)
            hits = hn(tags=f"comment,author_{a}", numericFilters="created_at_i>1388534400,created_at_i<1640995200", hitsPerPage=1000)
            threads = {}
            for c in hits:
                if ok(clean(c["comment_text"])):
                    threads.setdefault(c["story_id"], clean(c["comment_text"]))
            texts = list(threads.values())
            if len(texts) >= HELD + SAMPLES + 25:
                R.shuffle(texts)
                out.append({"held": texts[:HELD], "samples": texts[HELD:HELD + SAMPLES], "ref": texts[HELD + SAMPLES:][:60]})
            break  # at most one author per time window
    return out


def pmap(f, xs):
    with cf.ThreadPoolExecutor(8) as p:
        return list(p.map(f, xs))


def grams(t):
    t = re.sub(r"\s+", " ", t.lower().replace("’", "'").replace("“", '"').replace("”", '"'))
    return collections.Counter(t[i:i + n] for n in (2, 3, 4) for i in range(len(t) - n + 1))


def main():
    data = cached("authors", collect)
    items = [(a, h) for a in range(AUTHORS) for h in range(HELD)]

    def brief(i):
        t = data[i[0]]["held"][i[1]]
        return (f"Reader: people in a Hacker News thread. Format: a comment of about {len(t.split())} words.\nNotes:\n"
                + draft.via_api(pairs.NOTES.format(t), None))
    briefs = cached("briefs", lambda: pmap(brief, items))

    def write(arm):
        def one(k):
            voice = data[items[k][0]]["samples"] if arm == "voice" else []
            if arm == "plain":
                return draft.via_api("Write this comment. Return only the comment.\n\n" + briefs[k], None).strip()
            d, e = draft.make_drafts(briefs[k], 1, "api", None, voice)
            if e:
                raise RuntimeError(e)
            return d[0]
        return lambda: pmap(one, range(len(items)))
    arms = {a: cached(a, write(a)) for a in ("plain", "no_voice", "voice")}
    arms["human"] = [data[a]["held"][h] for a, h in items]

    refs = [grams("\n".join(d["ref"])) for d in data]
    vocab = [g for g, _ in sum(refs, collections.Counter()).most_common(4000)]
    freq = [[r[g] / sum(r.values()) for g in vocab] for r in refs]
    mean = [sum(c) / AUTHORS for c in zip(*freq)]
    sd = [math.sqrt(sum((x - m) ** 2 for x in c) / AUTHORS) or 1 for c, m in zip(zip(*freq), mean)]
    z = lambda f: [(x - m) / s for x, m, s in zip(f, mean, sd)]
    cos = lambda a, b: sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
    zref = [z(f) for f in freq]

    def rank(text, a):
        g = grams(text); n = sum(g.values())
        v = z([g[x] / n for x in vocab]); s = [cos(v, r) for r in zref]
        return 1 + sum(x > s[a] for x in s)

    JUDGE = ("List each factual claim, experience, or opinion in the COMMENT that the NOTES do not support. Rewording is fine. "
             'Return only a JSON array of short strings, [] if none.\n\n<notes>\n{}\n</notes>\n\n<comment>\n{}\n</comment>')

    def extra(p):
        m = re.search(r"\[.*\]", draft.via_api(JUDGE.format(briefs[p[1]], arms[p[0]][p[1]]), None), re.S)
        return json.loads(m.group())
    todo = [(a, k) for a in ("plain", "no_voice", "voice") for k in range(len(items))]
    R.shuffle(todo)
    claims = {f"{a}/{k}": v for a, k, v in cached("claims", lambda: [[*p, v] for p, v in zip(todo, pmap(extra, todo))])}

    ranks = {arm: [rank(t, items[k][0]) for k, t in enumerate(ts)] for arm, ts in arms.items()}
    extras = {arm: [len(claims[f"{arm}/{k}"]) for k in range(len(items))] for arm in arms if arm != "human"}
    (W / "scores.json").write_text(json.dumps({"ranks": ranks, "extras": extras}))
    report([{"ranks": ranks, "extras": extras}])


def p_value(d):
    """One-sided sign-flip test over authors: how often would random signs give a sum this large?"""
    rng, n = random.Random(0), 100_000
    return (1 + sum(sum(x if rng.random() < .5 else -x for x in d) >= sum(d) for _ in range(n))) / (n + 1)


def report(runs):
    print(f"{'arm':9} right author  top 3    mean rank  unsupported/piece")
    for arm in runs[0]["ranks"]:
        rk = [x for r in runs for x in r["ranks"][arm]]
        ex = [x for r in runs for x in r["extras"].get(arm, [])]
        print(f"{arm:9} {sum(x == 1 for x in rk):4}/{len(rk)}    {sum(x <= 3 for x in rk):4}/{len(rk)}  {sum(rk) / len(rk):7.2f}"
              f"    {f'{sum(ex) / len(ex):.2f}' if ex else '-'}")
    by_author = lambda get: [sum(get(r, k) for k in range(a * HELD, (a + 1) * HELD)) for r in runs for a in range(AUTHORS)]
    for o in ("plain", "no_voice"):
        d = by_author(lambda r, k: (r["ranks"]["voice"][k] == 1) - (r["ranks"][o][k] == 1))
        e = by_author(lambda r, k: r["extras"][o][k] - r["extras"]["voice"][k])
        print(f"voice vs {o}: {sum(d):+} right-author picks, p = {p_value(d):.4f}; {sum(e)} fewer unsupported claims, p = {p_value(e):.4f}")


if POOL:
    report([json.loads((Path(d) / "scores.json").read_text()) for d in sys.argv[2:]])
else:
    main()
