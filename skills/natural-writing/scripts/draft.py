#!/usr/bin/env python3
"""Get independent drafts of a brief from a second model. Standard library only.

  python3 draft.py brief.md [-n 2] [--via codex|claude|api|base] [--model M] [--voice DIR|none] [--out DIR]

Settings for api and base: NATURAL_WRITING_URL (such as http://localhost:11434/v1), NATURAL_WRITING_MODEL,
NATURAL_WRITING_KEY. The brief and voice samples are sent to whichever model you choose.
"""
import argparse
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ASK = """Write the piece described in the brief below.

Write it the way a person who knows this material would write it for that reader. Use only facts from the brief; if
something is missing, leave it out and don't make it up. Say things plainly, start where the interest starts, and end
when you are done. Return only the piece.
"""
VOICE = """
These are samples of the author's own writing. Write in this voice: match the rhythm, word choice, bluntness and
punctuation. Take no facts from them.
"""
# Each draft starts somewhere different, so the choice between them is a real one.
STARTS = [
    "Open with the author's main point, said as bluntly as they would say it aloud.",
    "Open with the most concrete thing in the brief.",
    "Tell it in the order it happened, or the order the reader will meet it.",
    "Write it as a direct message to one specific reader, then stop.",
]

LIMIT = {False: 24000, True: 12000}  # characters of voice samples; less for a base model's shorter context


def samples(where, limit):
    """Text of the voice files, newest first, up to about `limit` characters."""
    if where == "none":
        return []
    given = where or os.environ.get("NATURAL_WRITING_VOICE")
    root = Path(given or "~/.natural-writing/voice").expanduser()
    if not root.is_dir():
        if given:
            sys.exit(f"voice folder not found: {root}")
        return []
    files = [p for p in root.rglob("*") if p.suffix.lower() in (".md", ".txt")
             and p.name.lower() != "readme.md" and not any(x.startswith(".") for x in p.relative_to(root).parts)]
    out, used = [], 0
    for p in sorted(files, key=lambda p: -p.stat().st_mtime):
        text = p.read_text(encoding="utf-8", errors="replace").strip()[: limit - used]
        if text:
            out.append(text)
            used += len(text)
        if used >= limit:
            break
    return out


def codex_path():
    return os.environ.get("NATURAL_WRITING_CODEX") or shutil.which("codex")


def pick():
    if os.environ.get("NATURAL_WRITING_URL"):
        return "api"
    order = ["codex", "claude"] if os.environ.get("CLAUDECODE") else ["claude", "codex"]
    for via in order:
        if codex_path() if via == "codex" else shutil.which(via):
            return via
    sys.exit("No second model found. Install the claude or codex CLI, or set NATURAL_WRITING_URL and "
             "NATURAL_WRITING_MODEL. The skill also works with one model.")


def run(cmd, prompt, cwd):
    # An empty folder keeps the caller's project files and instructions out of the draft.
    r = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", capture_output=True, cwd=cwd, timeout=600)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-600:])
    return r.stdout


def via_codex(prompt, model):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "draft.txt"
        cmd = [codex_path() or "codex", "exec", "--skip-git-repo-check", "-s", "read-only", "-o", str(out)]
        run(cmd + (["-m", model] if model else []) + ["-"], prompt, d)
        return out.read_text(encoding="utf-8")


def via_claude(prompt, model):
    with tempfile.TemporaryDirectory() as d:
        cmd = [shutil.which("claude") or "claude", "-p", "--tools", "", "--system-prompt", "You are a writer."]
        return run(cmd + (["--model", model] if model else []), prompt, d)


def post(path, body, model):
    url, model = os.environ.get("NATURAL_WRITING_URL"), model or os.environ.get("NATURAL_WRITING_MODEL")
    if not url or not model:
        raise RuntimeError("set NATURAL_WRITING_URL and NATURAL_WRITING_MODEL")
    head = {"Content-Type": "application/json"}
    if os.environ.get("NATURAL_WRITING_KEY"):
        head["Authorization"] = "Bearer " + os.environ["NATURAL_WRITING_KEY"]
    req = urllib.request.Request(url.rstrip("/") + path, json.dumps({"model": model, **body}).encode(), head)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)["choices"][0]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} from {url}: {e.read().decode(errors='replace')[:400]}") from None


def via_api(prompt, model):
    return post("/chat/completions", {"messages": [{"role": "user", "content": prompt}]}, model)["message"]["content"]


def via_base(brief, voice, model):
    """No instructions: earlier pieces, then notes, then the next piece for the model to continue."""
    doc = "".join(f"## Published\n\n{v}\n\n" for v in reversed(voice))
    doc += f"## Notes for the next one\n\n{brief}\n\n## Published\n\n"
    return post("/completions", {"prompt": doc, "max_tokens": 900, "temperature": 0.9, "top_p": 0.95,
                                 "stop": ["\n## "]}, model)["text"]


def make_drafts(brief, n, via, model=None, voice=()):
    """n independent drafts, in parallel. Returns (drafts, errors)."""
    if via == "base" and not voice:
        raise ValueError("base needs voice samples: a base model imitates what comes before.")

    def one(i):
        if via == "base":
            return via_base(brief, voice, model)
        shown = VOICE + "".join(f"\n<sample>\n{v}\n</sample>\n" for v in voice) if voice else ""
        prompt = f"{ASK}{STARTS[i % len(STARTS)]}\n{shown}\n<brief>\n{brief}\n</brief>\n"
        return {"codex": via_codex, "claude": via_claude, "api": via_api}[via](prompt, model)

    drafts, errors = [], []
    with cf.ThreadPoolExecutor(4) as pool:
        for job in [pool.submit(one, i) for i in range(n)]:
            try:
                drafts.append(job.result().strip())
            except Exception as e:  # one failed draft shouldn't lose the others
                errors.append(str(e))
    return drafts, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", help="file with the brief, or - for stdin")
    ap.add_argument("-n", type=int, default=2, help="how many drafts (default 2)")
    ap.add_argument("--via", choices=["codex", "claude", "api", "base"])
    ap.add_argument("--model")
    ap.add_argument("--voice", help="folder of voice samples, or none")
    ap.add_argument("--out", help="also save each draft to its own file in this folder")
    a = ap.parse_args()
    brief = (sys.stdin.read() if a.brief == "-" else Path(a.brief).read_text(encoding="utf-8")).strip()
    via = a.via or pick()
    voice = samples(a.voice, LIMIT[via == "base"])
    print(f"{a.n} draft(s) via {via}, {len(voice)} voice sample(s)", file=sys.stderr)
    try:
        drafts, errors = make_drafts(brief, a.n, via, a.model, voice)
    except ValueError as e:
        sys.exit(str(e))
    for i, d in enumerate(drafts, 1):
        print(f"===== draft {i} ({via}) =====\n{d}\n")
        if a.out:
            Path(a.out).mkdir(parents=True, exist_ok=True)
            (Path(a.out) / f"draft-{via}-{i}.md").write_text(d + "\n", encoding="utf-8")
    for e in errors:
        print(f"a draft failed: {e}", file=sys.stderr)
    sys.exit(0 if drafts else 1)


if __name__ == "__main__":
    main()
