# Model map: turning tiers into real models

Tiers are stable. Model names are not. The names live in the host files, so the rest of the skill never needs rewriting when a line-up changes:

| Host | File |
|---|---|
| Claude app, Claude Code, Claude API | `host-claude.md` |
| ChatGPT, Codex, OpenAI API | `host-openai.md` |
| anything else | `host-other.md` |

## Families, not versions

Vendors ship new versions of a model family every few months. The host files therefore name families (for example Astra, Sol, Luna; Haiku, Sonnet, Opus) and never a version number. Resolve a family to a real model at the moment of use:

1. Read the list the session actually offers: the model picker, the options the sub-agent tool accepts, or the vendor's models page.
2. Take the latest version of the family in that list. Prefer a family alias when the host accepts one, because an alias follows new versions on its own.
3. When several versions of a family are offered and cost is the priority (the ECONOMY profile, or the user said so), take the cheapest available version of that family that is still sufficient for the tier, and say which one was chosen.
4. A version the user pinned wins over rules 2 and 3.
5. If a family is not offered, move one family up. If a new family has appeared, place it by the vendor's own description of it.
6. Never write a model ID that is not in the list, and never carry a version number from memory or from an older run.

The only place a concrete version belongs is a configuration file that requires a full ID. Write it there, with the date, and treat it as something to update.

## Rules for any host

1. List what this environment really offers: the model picker, the options the sub-agent tool accepts, agent definition files, allow-lists on API keys, command-line flags.
2. Use real identifiers only. Never invent a model name, a price or a context size.
3. When prices are unknown, rank the options as cheap, mid and high and route with that.
4. Do not force diversity. Several workers on the same model is correct when it is the cheapest sufficient option.
5. Data sensitivity limits the map: private project data goes only to providers the user has authorized.
6. Name the model and effort for every worker. On most hosts an unset worker inherits the master's settings.
7. The session's own model is the master. Do not move the master down in the middle of a job, and name a model above the session's own only when the user or the project instructions ask for it.
8. If a model name is not offered, take the next tier up instead of guessing.

## Single-model hosts

A chat with one model, or an agent pinned to one model. Run mode B, C or D and map tiers to effort and review depth:

| Tier | Reasoning effort | Review |
|---|---|---|
| T0 | none, use the tool | the tool's own exit status |
| T1 | low | automated checks |
| T2 | low to medium | automated checks plus a quick read |
| T3 | medium to high | independent second pass |
| T4 | high | expert pass; the action itself behind the autonomy boundary |

## Mixing vendors in one job

A master from one vendor can direct workers from another when the host and the user's authorization allow it. Write each brief for the family that will read it, using the prompt habits in that family's host file, and keep contracts in plain files that every worker can read.

## Model-by-task maps inside an application

When the product being built calls models itself, through a gateway or a provider API, route by task type and not by tier alone: one model for code, one for written content, one for images, one cheap model for utility work such as suggestions, form filling and matching. Choose from current price and benchmark data for the task and the language, then fix the choice in configuration.

Rules that keep such a setup cheap and predictable:

- Use the model by task, never the other way round: no prose from the code model, no code from the writing model.
- Restrict the key to an allow-list of exactly the chosen models, and put a hard spending cap on it.
- Add no fallback or backup model unless the user asks for one.
- Set a maximum output size on every call. Bound retries (two, with backoff). Cache results so the same prompt is not paid for twice.
- Log the model name and the usage figures of every response, never prompts or keys.
- Read the key at runtime from the secret store by name. A human puts the value there.
- On a provider policy, permission or data-retention error, stop and report; do not switch models to get around it.
- On an empty or truncated answer, raise the output limit once, then report.
- Build a mock mode and cache demo content, so a provider outage does not stop a demo.
