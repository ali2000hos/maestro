# Model map: turning tiers into real models

Tiers are stable. Model names are not. The names live in the host files, so the rest of the skill never needs rewriting when a line-up changes:

| Host | File |
|---|---|
| Claude app, Claude Code, Claude API | `host-claude.md` |
| ChatGPT, Codex, OpenAI API | `host-openai.md` |
| anything else | `host-other.md` |

## Families, not versions

1. Honor user pins and host restrictions first. If a required version is unavailable, report the constraint and use only an authorized fallback.
2. Select a family suitable for the tier and task from the host guide. Filter candidates to models the current worker can actually use with the required tools, context, modalities and data permissions. A provider catalog alone cannot establish access.
3. By default, choose the latest compatible version of that family available to the worker. Use a family alias only when the host documents that it tracks the intended release.
4. For ECONOMY or an explicit cost priority, choose the cheapest available version in the family that still meets the capability and reliability floor. Compare known costs for the expected workload, including retries. If costs cannot be compared, use the default and disclose the uncertainty.
5. If no version qualifies and the family is unpinned, evaluate other allowed families against the same requirements. With a fixed model, adapt review depth and flag any unmet capability.

## Rules for any host

1. List what this environment really offers: the model picker, the options the sub-agent tool accepts, agent definition files, allow-lists on API keys, command-line flags.
2. Use real identifiers only. Never invent a model name, a price or a context size.
3. When prices are unknown, rank the options cheap, mid and high from the vendor's own descriptions, label the cost as unknown, and let performance observed on this job override the ranking.
4. Do not force diversity. Several workers on the same model is correct when it is the cheapest sufficient option.
5. Data sensitivity limits the map: private project data goes only to providers the user has authorized.
6. Set model and effort only when supported and permitted. Account for inherited settings.
7. The session's own model is the master. Do not move the master down in the middle of a job, and name a model above the session's own only when the user or the project instructions ask for it.

## Single-model hosts

A chat with one model, or an agent pinned to one model. Run mode B, C or D and map tiers to effort and review depth:

| Tier | Reasoning effort | Review |
|---|---|---|
| T0 | none, use the tool | the tool's own exit status |
| T1 | low | automated checks |
| T2 | low to medium | automated checks plus a quick read |
| T3 | medium to high | independent second pass |
| T4 | high | expert pass; the action itself needs existing authorization (step 2 of `SKILL.md`) |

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
