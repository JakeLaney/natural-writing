# Deploying it in a company

The service gives every tool and agent in the company one place to get drafts in the right voice. It is a small,
readable starting point: one Python file with no dependencies.

## Start it

```bash
cp .env.example .env    # then set the token, model and key
docker compose up -d --build
```

Without Docker, set the same variables and run `python3 server/server.py`.

`NATURAL_WRITING_URL` takes any OpenAI-compatible endpoint: OpenAI, an internal gateway, or your own vLLM, Ollama or
llama.cpp server. To reach a model on the host machine from the container, use `http://host.docker.internal:PORT/v1`.
To keep drafts inside your network, use a model you host.

## Add voices

Each folder in `voices/` is one voice: a person, a team or a brand. Put five to ten pieces in it that people wrote
without AI (see [voice samples](../skills/natural-writing/references/voice.md)). New folders are picked up without a
restart. Git ignores everything in `voices/` except the example, so keep the real ones in private storage and mount
them. Get people's agreement before adding their writing.

## Use it

```bash
curl http://localhost:8080/draft \
  -H "Authorization: Bearer $SERVICE_TOKEN" -H "Content-Type: application/json" \
  -d '{"voice": "example", "n": 2, "brief": "Reader: customers. Point: exports are fixed. Facts: broken Tuesday to Thursday, no data lost, run it again."}'
```

You get back:

```json
{"drafts": [{"text": "...", "added": {}, "missing": {}, "places_to_look": []}], "failed": 0}
```

`added` lists numbers, links, quotations and names that aren't in the brief. An empty list is not a fact check: the
service can't see an invented cause, feeling or role. Have a person read and choose before anything goes out.

`POST /check` runs the same report on text from anywhere: `{"draft": "...", "source": "..."}`. `GET /voices` lists the
voices.

Agents can use the skill and call the service for drafts. Add this to their instructions:

> For anything people will read, follow the natural-writing skill. Get second drafts from POST https://YOUR-HOST/draft
> with voice "YOUR-VOICE".

## Before real use

What the service does: checks one shared token, refuses to listen on a network address without one, limits request size
and concurrency, runs as a non-root user, and logs paths and timings but never briefs or drafts. If the model provider
returns an error, its message goes to the log, and some providers quote the request in it.

What it leaves to you:

- **HTTPS and sign-in.** Put it behind your proxy or gateway. Everyone with the token can use every voice, so run
  separate instances if voices need separate access.
- **Spending.** There are no per-user limits. Set a cap with your provider.
- **Disclosure.** Decide when your readers should be told AI helped.

## Find out whether it works for you

Take 30 real pieces your team wrote by hand. Write a brief for each, get a draft from the service and one from your
usual prompt, and show readers both in random order without labels. Count which they prefer, and count factual errors
separately. Use people for this: models are poor judges of it ([evidence](../skills/natural-writing/references/evidence.md)).
