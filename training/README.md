# Training a model on your own writing

Try this after voice samples, if they aren't close enough. It has the strongest evidence of anything in this repo, from
a study that used each author's complete books. How little text is enough is an open question, so treat a run on a few
dozen posts as an experiment.

**1. Make the data.** With the `NATURAL_WRITING_*` variables set:

```bash
python3 training/pairs.py voices/me --out data/
```

A model writes plain notes for each passage, and each training pair goes from those notes to what the person wrote. Your
writing is sent to that model, so use a local one if it's private. Read 20 pairs before training: if the notes borrow
the author's phrasing or lose facts, use a better model for them.

**2. Train.** The files are chat-format JSONL, which Axolotl, TRL, Unsloth and hosted fine-tuning services read. An
8B to 14B model with a LoRA on a 24 GB GPU is a sensible start, and a base model carries less of the assistant voice
than a chat model. Watch the held-out loss and stop when it turns up, which can happen after one pass.

**3. Compare blind.** Write the held-out pieces with the tuned model and with your current setup, and let people choose.
Check facts separately, because tuned models drift on them.

**4. Serve it** from any OpenAI-compatible server and point `NATURAL_WRITING_URL` at it.

Only train on writing you have the rights to, with the author's agreement.
`pairs.py` has been run end to end. The training step hasn't been tested as part of this repo.
