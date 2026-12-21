# Host notes: OpenAI (ChatGPT, Codex, OpenAI API)

Checked against OpenAI's documentation on 2026-12-21. Model names and line-ups change, so confirm against what the current session lists before relying on a name.

## Install and invoke

- Codex CLI and the IDE extension read skills from `$HOME/.agents/skills/` (user), from `.agents/skills/` in a repository (every directory from the working directory up to the repository root), and from `/etc/codex/skills` (admin). The folder name is the skill name: `.agents/skills/maestro/`. Symlinked skill folders are followed.
- Invoke in Codex with `$maestro`, or pick it from `/skills`.
- Codex selects a skill on its own mainly from the skill's name, and from Codex CLI 0.176.0 descriptions are left out of the initial skills list by default (`omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` restores them). The name "maestro" does not describe a task, so start a large job by invoking the skill explicitly.
- ChatGPT: open Skills (under Plugins), choose Add or Create, then "Upload from your computer". Invoke with `@`. Standalone skills run in the ChatGPT desktop app, Codex CLI and the IDE extension; a skill packaged inside a plugin is also available on the web and mobile. Check the current help article for which plans include skills.
- The API accepts uploaded skill bundles; see OpenAI's Skills guide.
- Where skills cannot load, put `portable-prompt.md` in `AGENTS.md`. Codex reads `~/.codex/AGENTS.md` first, then `AGENTS.md` files from the project root down to the working directory, joined in that order up to 32 KiB by default (`project_doc_max_bytes`).

## Tiers to models

A starting map built from OpenAI's own descriptions of the models. Tune it with measurements from real work.

| Tier | Model | Reasoning effort |
|---|---|---|
| T0 | tools: shell, search, tests, linters, scripts | none |
| T1 | `gpt-6-luna` (focused, high-volume work) | `low` |
| T2 | `gpt-6.2-sol` (everyday work, coding, agents at scale) | `low` to `medium` |
| T3 | `gpt-6.2-sol` at `high`; `gpt-6.3-astra` at `medium` when the problem needs the flagship | `medium` to `high` |
| T4 | `gpt-6.3-astra` (hardest projects) | `high` |

- `gpt-6.1-terra` is the choice for units built around visual reasoning or computer use.
- OpenAI's effort guidance: `low` for routine extraction and small edits, `medium` for judgment calls, `high` for difficult debugging and careful review, `xhigh` or `max` only when `high` falls short and the gain justifies the time and cost. Astra and Sol have no `none` setting; use `low`.
- Codex also lists an `ultra` effort. Check what it does in the current documentation before combining it with delegation from this skill.

## Sub-agents in Codex

- Codex spawns sub-agents after a direct request, or when project or skill instructions ask for delegation. Step 4 and step 7 of this skill are such instructions. Say in the opening line that work is being delegated.
- A sub-agent with nothing configured inherits the parent's model and effort. Set them in one of three places, highest precedence first:
  1. in the spawn request itself ("use gpt-6-luna at low effort for this worker");
  2. `[agents]` in `~/.codex/config.toml`: `default_subagent_model` and `default_subagent_reasoning_effort`;
  3. otherwise the parent's values.
- A custom agent is a TOML file in `~/.codex/agents/` (personal) or `.codex/agents/` (project) with its own `model` and `model_reasoning_effort`; a value in the file wins for that agent.
- Built-in agents: `default` (general), `worker` (implementation and fixes), `explorer` (read-heavy exploration). Route T1 exploration to `explorer` and T1 or T2 implementation to `worker`.
- Sub-agents inherit the parent's sandbox policy, approval mode, provider, MCP servers and skills. A custom agent file cannot override the sandbox or approval settings.
- `agents.max_concurrent_threads_per_session` caps how many run at once.
- Sub-agent runs use more tokens than a comparable single-agent run, because each agent does its own model and tool work. Delegate only units that pass the delegation test in step 4.

A cheap default for workers, so that an unset model never lands on the flagship:

```toml
# ~/.codex/config.toml
[agents]
default_subagent_model = "gpt-6.2-sol"
default_subagent_reasoning_effort = "low"
```

## Prompt habits that work with GPT models

Applies when a GPT model is the master and when a brief is written for a GPT worker.

- GPT-6 models follow skill files and `AGENTS.md` closely, and unclear or conflicting guidance can make them stop early. Keep briefs free of contradictions. User instructions override this skill; when a line blocks progress, name the line and continue with the rest.
- They tend to ask or wait for approval sooner than needed. Infer intent from context, treat "can you" and "help me" as a request to do the work, and finish all authorized, reversible and read-only work first so approval is the last step. The autonomy boundary in `SKILL.md` lists exactly what needs approval; a blanket "always ask" rule works worse than that list.
- They may delegate less than the plan calls for. Say when and how much to parallelize, as step 4 and step 7 do, and ask for readable messages between agents.
- They tend to run broad tests for small edits. Scale validation to the change and rerun checks only after new changes or failures.
- Their output leans toward lists, tables and heavy formatting. Ask for concise paragraphs, lists only for parallel or sequential content, and the main point first.
- In a brief, state the result wanted, who it is for, the context and constraints, what counts as done, which decisions the worker may make alone and when it must ask. Describe the destination; rigid step-by-step recipes now hurt more than they help.
- Put stable instructions and reference material first and keep tool definitions unchanged across turns, so prompt caching applies.

## Sources

- https://learn.chatgpt.com/docs/build-skills
- https://learn.chatgpt.com/docs/agent-configuration/subagents
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://developers.openai.com/api/docs/models
- https://developers.openai.com/api/docs/guides/latest-model
- https://openai.com/index/practical-guide-building-gpt-6/
- https://help.openai.com/en/articles/20001066-skills-in-chatgpt
