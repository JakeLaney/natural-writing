# Using a second model

```bash
python3 scripts/draft.py brief.md            # two drafts from whichever other model is set up
python3 scripts/draft.py brief.md -n 3 --via codex --model MODEL
```

It needs Python 3.9 or newer and nothing else. Voice samples are read from the voice folder; `--voice DIR` changes the
folder and `--voice none` skips them.

| `--via` | What it calls | Needs |
|---|---|---|
| `codex` | the Codex CLI | `codex` signed in (`NATURAL_WRITING_CODEX` sets another path) |
| `claude` | the Claude Code CLI | `claude` signed in |
| `api` | any OpenAI-compatible chat endpoint | `NATURAL_WRITING_URL`, `NATURAL_WRITING_MODEL`, and `NATURAL_WRITING_KEY` if it wants one |
| `base` | a base model's text completion endpoint | the same three variables |

With no `--via`, it uses the API if those variables are set, and otherwise the CLI that isn't the one running you. It
never picks up a general key such as `OPENAI_API_KEY` by itself.

**Privacy.** The brief and voice samples go to that provider. Ask the author first if they are confidential, or use a
local endpoint (Ollama, llama.cpp, vLLM and LM Studio all have one).

## Base models

A base model has not had the chat training that produces the assistant voice, and its text measures closer to human
writing. It also doesn't follow instructions: it continues a document. `--via base` lays your voice samples out as
earlier pieces and lets the model write the next one, so it needs samples.

Expect it to wander. In a trial with Qwen3.5-4B-Base and two samples, both drafts sounded human and neither used the
brief: one was about a billing API nobody had mentioned. Treat this as an experiment for larger base models or many
samples, use the output only for openings and rhythm, and never publish it as is.

## Going further: a model trained on one author

This has the best evidence of anything here. In a blinded study, expert readers went from strongly preferring human
writers to preferring the model once it was trained on an author's complete books. That was with most of a million words
or more per author, so a few dozen posts may not do it. If you try, train on pairs of (plain summary → what the author
really wrote), hold some pieces out, and have people compare blind. Serve the result behind `--via api`.
