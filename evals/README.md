# Does it work?

**Tested, December 2026:** with voice samples, `draft.py` writes closer to the real author than a plain prompt to the
same model, and makes up less. **Not tested:** whether people prefer reading it, and the full skill with an agent
running it.

## The test

We took Hacker News comments from 2014 to 2021, before ChatGPT. A model reduced held-out comments to neutral notes, and
the same model (gpt-6.1-terra) wrote each one up again in three ways. Each result was then compared, by its patterns of
letters and words, with other writing by ten authors. Chance of matching the right one is 1 in 10.

The pass mark was set before the first run: more right-author matches than the plain prompt at p < 0.05, and no more
unsupported claims.

| Run | | Right author | Unsupported claims per piece |
|---|---|---|---|
| **First,** 10 authors, 40 pieces | Plain prompt | 14 (35%) | 0.72 |
| | `draft.py`, no samples | 16 (40%) | 0.15 |
| | `draft.py` with 10 samples | 20 (50%) | 0.07 |
| | The person's real comment | 28 (70%) | |
| **Confirmation,** 30 new authors, 120 pieces | Plain prompt | 32 (27%) | 1.00 |
| | `draft.py`, no samples | 33 (28%) | 0.17 |
| | `draft.py` with 10 samples | 54 (45%) | 0.27 |
| | The person's real comment | 64 (53%) | |

**The first run missed the pass mark** (p = 0.08). We changed nothing about the tool or the scoring and ran a larger
test on new authors, which passed (p < 0.001 for both measures).

What it shows: the samples do the voice work, since without them the match is no better than a plain prompt. The
drafting instructions account for the drop in made-up claims.

## Limits

- Matching an author's patterns isn't the same as being good to read.
- Unsupported claims were counted by the same model that wrote the pieces, and some are small rewordings. The plain
  prompt was also not told to stick to the notes.
- One model, one kind of writing, short pieces.
- The model may have seen some of these comments in training. That applies equally to every row.

## Run it

```bash
python3 evals/voice_test.py work/run1 101          # needs the NATURAL_WRITING_* settings; about 280 short model calls
python3 evals/voice_test.py --pool work/run1 work/run2
python3 evals/blind_page.py blind-test.html work/run1    # a blind reading test for people
```

The comments belong to the people who wrote them, so they aren't included here. Hacker News search results can shift, so
a rerun may draw different authors.
