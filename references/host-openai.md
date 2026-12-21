# Host notes: OpenAI (ChatGPT, Codex, OpenAI API)

Checked against OpenAI's documentation on 2026-12-21. Models are named here by family only, never by version, so this file stays valid when a new version ships.

## Install and invoke

- Codex CLI and the IDE extension read skills from `$HOME/.agents/skills/` (user), from `.agents/skills/` in a repository (every directory from the working directory up to the repository root), and from `/etc/codex/skills` (admin). The folder name is the skill name: `.agents/skills/maestro/`. Symlinked skill folders are followed.
- Invoke in Codex with `$maestro`, or pick it from `/skills`.
- Codex selects a skill on its own mainly from the skill's name, and recent Codex CLI versions leave descriptions out of the initial skills list by default (`omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` restores them). The name "maestro" does not describe a task, so start a large job by invoking the skill explicitly.
- ChatGPT: open Skills (under Plugins), choose Add or Create, then "Upload from your computer". Invoke with `@`. Standalone skills run in the ChatGPT desktop app, Codex CLI and the IDE extension; a skill packaged inside a plugin is also available on the web and mobile. Check the current help article for which plans include skills.
- The API accepts uploaded skill bundles; see OpenAI's Skills guide.
- Where skills cannot load, put `portable-prompt.md` in `AGENTS.md`. Codex reads `~/.codex/AGENTS.md` first, then `AGENTS.md` files from the project root down to the working directory, joined in that order up to 32 KiB by default (`project_doc_max_bytes`).

## Tiers to model families

OpenAI names its general models by family. On the check date the families were, from strongest to cheapest:

| Family | OpenAI describes it as |
|---|---|
| Astra | the flagship, for the hardest projects |
| Sol | everyday work, coding and agents at scale; the balance of intelligence and cost |
| Terra | fast, efficient visual reasoning and computer use |
| Luna | efficient, focused, high-volume tasks; the cheapest |

A starting map. Tune it with measurements from real work.

| Tier | Model | Reasoning effort |
|---|---|---|
| T0 | tools: shell, search, tests, linters, scripts | none |
| T1 | the latest Luna | `low` |
| T2 | the latest Sol | `low` to `medium` |
| T3 | the latest Sol at `high`; the latest Astra at `medium` when the problem needs the flagship | `medium` to `high` |
| T4 | the latest Astra | `high` |

Turn a family into a real model ID with the rules in `model-map.md` ("Families, not versions"), reading the list from the session's model picker or from OpenAI's models page.

- Terra is the choice for units built around visual reasoning or computer use.
- OpenAI's effort guidance: `low` for routine extraction and small edits, `medium` for judgment calls, `high` for difficult debugging and careful review, anything above `high` only when `high` falls short and the gain justifies the time and cost. Some families have no `none` setting; use `low` there.
- Codex also lists an `ultra` effort. Check what it does in the current documentation before combining it with delegation from this skill.

## Sub-agents in Codex

- Codex spawns sub-agents after a direct request, or when project or skill instructions ask for delegation. Step 4 and step 7 of this skill are such instructions. Say in the opening line that work is being delegated.
- A sub-agent with nothing configured inherits the parent's model and effort. Set them in one of three places, highest precedence first:
  1. in the spawn request itself ("use the latest Luna at low effort for this worker", resolved to its real ID);
  2. `[agents]` in `~/.codex/config.toml`: `default_subagent_model` and `default_subagent_reasoning_effort`;
  3. otherwise the parent's values.
- A custom agent is a TOML file in `~/.codex/agents/` (personal) or `.codex/agents/` (project) with its own `model` and `model_reasoning_effort`; a value in the file wins for that agent.
- Built-in agents: `default` (general), `worker` (implementation and fixes), `explorer` (read-heavy exploration). Route T1 exploration to `explorer` and T1 or T2 implementation to `worker`.
- Sub-agents inherit the parent's sandbox policy, approval mode, provider, MCP servers and skills. A custom agent file cannot override the sandbox or approval settings.
- `agents.max_concurrent_threads_per_session` caps how many run at once.
- Sub-agent runs use more tokens than a comparable single-agent run, because each agent does its own model and tool work. Delegate only units that pass the delegation test in step 4.

A cheap default for workers, so that an unset model never lands on the flagship. A config file needs a real ID, so this is the one place a version gets written; update it when a new Sol ships:

```toml
# ~/.codex/config.toml
[agents]
default_subagent_model = "<ID of the latest Sol, from the model list>"
default_subagent_reasoning_effort = "low"
```

## Prompt habits that work with GPT models

Applies when a GPT model is the master and when a brief is written for a GPT worker.

- Current GPT models follow skill files and `AGENTS.md` closely, and unclear or conflicting guidance can make them stop early. Keep briefs free of contradictions. User instructions override this skill; when a line blocks progress, name the line and continue with the rest.
- They tend to ask or wait for approval sooner than needed. Infer intent from context, treat "can you" and "help me" as a request to do the work, and finish all authorized, reversible and read-only work first so approval is the last step. The autonomy boundary in `SKILL.md` lists exactly what needs approval; a blanket "always ask" rule works worse than that list.
- They may delegate less than the plan calls for. Say when and how much to parallelize, as step 4 and step 7 do, and ask for readable messages between agents.
- They tend to run broad tests for small edits. Scale validation to the change and rerun checks only after new changes or failures.
- Their output leans toward lists, tables and heavy formatting. Ask for concise paragraphs, lists only for parallel or sequential content, and the main point first.
- In a brief, state the result wanted, who it is for, the context and constraints, what counts as done, which decisions the worker may make alone and when it must ask. Describe the destination; rigid step-by-step recipes now hurt more than they help.
- Put stable instructions and reference material first and keep tool definitions unchanged across turns, so prompt caching applies.

These habits were described for the generation current on the check date. When a new generation ships, read its prompting guide before trusting this list.

## Sources

- https://learn.chatgpt.com/docs/build-skills
- https://learn.chatgpt.com/docs/agent-configuration/subagents
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://developers.openai.com/api/docs/models
- https://developers.openai.com/api/docs/guides/latest-model
- https://help.openai.com/en/articles/20001066-skills-in-chatgpt
