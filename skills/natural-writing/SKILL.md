---
name: natural-writing
description: Write or edit prose so it reads like a person wrote it for a reader, using the author's own voice samples, real details and, when available, parallel drafts from a second model. Use for blog posts, social posts, emails, announcements, docs, READMEs, reports, bios, PR descriptions and any longer message to people, and whenever the user says a text sounds like AI, sounds robotic, is slop, or should sound more natural, more human or more like them. Not for code, or for getting text past an AI detector.
license: MIT
---

# Natural writing

The goal is prose the reader is glad to read and the author would put their name on.

AI prose goes wrong in two places. It starts from too little, so the model fills the gaps with general statements.
Then it gets polished, and every pass moves it further from how people write. Models can't see the second problem: in
one blinded study, people preferred the heavily revised essays 8% of the time, and Claude judges preferred them 98% or
more. Your own feeling that a revision improved things is weak evidence. (Sources: `references/evidence.md`.)

So put the effort in before the first draft, and stop early after it.

## 1. Get the material

Good writing is mostly specific facts and a point of view. Before drafting, know:

- who will read it, and what they should know or do afterwards
- the one thing the author wants to say, including the part they'd say out loud but might soften in writing
- the particulars: what happened, numbers, names, what surprised them, what went wrong, what they still doubt

Look for these in the conversation, files and links you already have. If the piece needs something only the author
knows, ask a few pointed questions in one message ("What did you try first?", "What would you tell a friend about
this?"). If you can't ask, write a shorter piece from what you have. **Never invent an anecdote, number, quote,
feeling or experience to make text sound human.**

## 2. Get the voice

Look for the author's samples in `$NATURAL_WRITING_VOICE`, or `~/.natural-writing/voice/` if that isn't set. Read
three to five that are closest in kind to this piece. No folder? Use writing by the author that you can already see:
their messages in this conversation, or older posts they point to. Make sure a person wrote it.

Match what you find: sentence length, how they open, contractions, how blunt they are, what they joke about, how much
they explain. Samples outrank every style preference here. If the author uses dashes and fragments, so do you. Borrow
style from the samples, never facts.

With no samples, write the way a knowledgeable person would explain this to that reader across a table.
Setup is in `references/voice.md`.

## 3. Draft

Write a brief: the reader, the point, the particulars, the length and format. For a short message, one draft is enough.
For anything longer, write two that really differ in where they start and what they lead with, each from scratch.

For a longer piece, if a second model is set up, get two more from the same brief (`scripts/draft.py`, see
`references/second-model.md`). A second model is useful for an *independent* draft. Don't have it polish yours, which
adds its habits on top of your own.

## 4. Choose

First reread each draft against the brief and drop any that invents something: a feeling, a cause, a job title, an
event, a thought nobody had. This is the most common way a lively draft goes wrong. Cut the invention if the rest is
worth saving.

Then take the draft that says the most in the plainest way, and prefer it whole over a blend of all of them. Between two
good ones, choose the one that sounds less finished: the impressive one is usually the one people like less. When it
matters and the author is around, show them two and let them pick. Their pick is worth more than any model's score.

## 5. Edit once

One pass, mostly deleting. The usual problems:

- an opening that warms up before the point, or an ending that repeats it or draws a lesson
- a denial set up only to be corrected ("it's not X, it's Y")
- a sentence that would fit any piece on any topic
- three parallel items where there were really two, or five
- drama: one-line verdicts, staged reveals, metaphors standing in for what happened
- compressed jargon: stacked nouns, dropped articles, labels the reader has never seen
- headings, bold and bullets around something that is really a paragraph
- every sentence the same length, every paragraph the same shape

Leave the rest alone. A slightly awkward sentence that sounds like the author beats a smooth one that doesn't. Keep
hedges that carry real uncertainty, and don't add slang, typos or fake doubt.

Then check it against the brief or original:

```bash
python3 scripts/check.py draft.md --source brief.md
```

It lists numbers, names, links and quotes that appeared or vanished, and points at common tells. It can't see an
invented feeling, cause or role, so a clean result doesn't replace your own reading. Treat the tells as places to look;
a good sentence can stay.

**Then stop.** If the result is still wrong, the brief is missing something: go back to step 1 and write a new draft.
Don't run another polish.

## Editing someone's existing text

If a person wrote it, change as little as possible: fix what they asked about and leave their phrasing. If a model
wrote it, pull the facts out into a brief and draft again, which works better than sanding the old version. Either
way, keep every fact, quote, number, qualifier and commitment.

## What to hand back

Return the finished piece, and nothing about the process unless asked. Mention separately anything you had to assume
and any gap where one real detail from the author would help most.

If the user wants text to pass an AI detector, say that this skill aims at readers and makes no promise about
detectors. Where disclosure of AI help is expected, the author should disclose it.
