# Voice samples

A voice folder is a few files of the author's own writing, in `~/.natural-writing/voice/` or wherever
`NATURAL_WRITING_VOICE` points. Plain text or Markdown, one piece per file. Name files by kind so the right ones are
easy to choose: `blog-queue-outage.md`, `x-posts.md`, `email-to-customer.md`.

**What to put in it.** Five to ten pieces the author wrote without AI and still likes. Sent emails, Slack explanations
and old posts often carry more voice than polished articles. Skip anything a model drafted or cleaned up, because it
teaches the voice you are trying to lose. Text from before 2023 is a safe source.

**Keep it private.** Samples are personal and often contain other people's names. Never commit them to a public repo.
To share them across devices, use a private repo or a synced folder:

```bash
git clone git@github.com:YOU/my-voice.git ~/.natural-writing/voice
```

**Corrections are the best samples.** When the author rewrites something you drafted, offer to save their final version
to the folder. If they give a standing preference ("never open with a question"), offer to add it to `notes.md` there.
Keep that file short; examples teach more than rules.

**Building the folder for someone.** Ask where their writing lives, collect candidates, and let them choose. Don't
write a description of their style in place of the samples: a description flattens it.
