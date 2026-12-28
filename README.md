# natural-writing

Help AI write things people are glad to read. This is an open-source starting point with three parts:

- **A skill** that agents such as Claude Code and Codex follow when they write for people.
- **A service** you can run in your company, so any tool can get drafts in a person's, team's or brand's voice, from any model.
- **A data tool** that turns your own writing into fine-tuning data, for when samples aren't enough.

## How it works

Most tools for this take a finished draft and polish it. The research points the other way. In
[one blinded study](https://arxiv.org/abs/2612.40127), people preferred essays an AI had revised 16 times over the
first draft only 8% of the time, while Claude models judging the same pairs preferred them 98% of the time or more. The
polishing made the essays worse and the models couldn't tell.

So the work happens before and during the first draft:

1. **Material.** Gather real details and the author's actual point. Ask for what's missing, and never invent it.
2. **Voice.** Match samples of the author's own writing.
3. **Independent drafts.** Write two, and get two more from a second model working from the same brief.
4. **Choose.** Drop drafts that made something up, then take the plainest. The author picks when it matters.
5. **One edit,** mostly cutting, then a check for numbers, names, links and quotes that changed. Then stop.

## Use the skill

```bash
npx skills add JakeLaney/natural-writing
```

Claude Code, as a plugin:

```bash
claude plugin marketplace add JakeLaney/natural-writing
```

```bash
claude plugin install natural-writing@natural-writing
```

For any other agent, put this in its instructions:

> When you write anything people will read, follow
> https://github.com/JakeLaney/natural-writing/blob/main/skills/natural-writing/SKILL.md

Then add a few things you wrote yourself to `~/.natural-writing/voice/`
([how to choose them](skills/natural-writing/references/voice.md)). This matters more than any other setting. The second
model is optional ([setup](skills/natural-writing/references/second-model.md)).

## Run the service

```bash
cp .env.example .env    # then set the token, model and key
docker compose up -d --build
```

Then `POST /draft` with a brief and a voice. [The deployment guide](docs/deploy.md) covers voices, the API, what to add
before real use, and how to test it on your own readers.

## Example

The brief was a few facts about moving a nightly job from Kubernetes to cron. The voice was the two short samples in
[`voices/example`](voices/example). This is the start of a second model's draft, unedited:

> I moved our nightly report off Kubernetes and into cron on one box. I think more teams should do this.
>
> The job runs for 40 minutes a night. On Kubernetes it took three YAML files and a Helm chart to run it, and about
> twice a month it didn't run. Mostly it had trouble pulling the image.
>
> It's been 71 nights on the one box and the job's failed once. I let the disk fill up. That one's on me.

## Does it work?

On 30 authors it was given ten samples each for, `draft.py` produced text that matched the right author 45% of the time,
against 27% for a plain prompt to the same model and 53% for the author's real writing. Made-up claims fell from 1.00 to
0.27 per piece. An earlier, smaller run pointed the same way but missed its pass mark.
[Method, both results and limits](evals/README.md).

## What we don't know

- Whether people prefer reading it. Nobody has tested that yet, or the full skill run by an agent. Each step has a
  source or is marked as judgment in [the evidence notes](skills/natural-writing/references/evidence.md).
- In a small trial, a current model given a detailed brief already wrote well without the skill. Expect the most from
  the brief and the voice samples, and less from everything else.
- The fact check catches changed numbers, names, links and quotes. It misses invented feelings, causes and roles.
- It isn't built to beat AI detectors and makes no claims about them.

MIT licensed. The scripts and service use only the Python standard library, 3.9 or newer.
