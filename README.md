# Maestro

A model-agnostic skill that runs multi-step work as a managed job: the Universal AI Orchestrator (UAO).

It captures the user's intent, splits the work, routes each piece to the cheapest capable method across five tiers, writes a prompt fitted to each sub-agent, runs independent work in parallel, recovers from failures, and verifies the result against the original request.

Maestro uses the open [Agent Skills](https://agentskills.io) format, so the same folder works in Claude (app and Claude Code), in OpenAI's ChatGPT and Codex, and in other agents that read `SKILL.md`. For tools that cannot load skills there is a compact prompt to paste into `AGENTS.md` or a system prompt.

| Tier | Executor | Typical work |
|---|---|---|
| T0 Deterministic | tools and scripts | search, formatting, tests, builds, arithmetic |
| T1 Economy | cheapest capable model | boilerplate, simple edits, pattern replication |
| T2 Standard | cost-efficient general model | features, endpoints, components, tests |
| T3 Advanced | advanced reasoning model | hard debugging, cross-module work, database design |
| T4 Expert / Master | strongest suitable model | orchestration, architecture, contracts, final review |

## Install

The folder must be named `maestro`, the same as the skill.

| Host | Where | Invoke |
|---|---|---|
| Claude Code | `~/.claude/skills/maestro/` or `.claude/skills/maestro/` in a repository | `/maestro` |
| Claude app | zip the folder as `maestro.skill` and add it as a skill | by name, or automatically |
| Codex CLI and IDE extension | `~/.agents/skills/maestro/` or `.agents/skills/maestro/` in a repository | `$maestro` or `/skills` |
| ChatGPT | Skills (under Plugins), then Add, then "Upload from your computer" | type `@` and pick maestro |
| Other agents | usually `.agents/skills/maestro/`; check the tool's documentation | varies |
| No skill support | paste `references/portable-prompt.md` into `AGENTS.md`, a rules file or the system prompt | always on |

```sh
# Claude Code
git clone https://github.com/ali2000hos/maestro ~/.claude/skills/maestro

# Codex
git clone https://github.com/ali2000hos/maestro ~/.agents/skills/maestro

# Many agents at once, with the open-source skills CLI (third-party)
npx skills add ali2000hos/maestro

# Package for the Claude app
cd .. && zip -r maestro.skill maestro -x 'maestro/.git/*' 'maestro/README.md'
```

## Use

Invoke the skill by name at the start of a large job. Hosts can also select it on their own, but that is not guaranteed, and Codex selects mainly by skill name. On long sessions invoke it again at the start of each wave of work.

Two settings decide most of the cost, on every host:

- A worker with no model set usually inherits the master's model. Maestro names a model and a reasoning effort for every worker; on Codex you can also set a cheap default in `config.toml` (see `references/host-openai.md`).
- Workers usually do not see the conversation. Project-wide rules that every worker must follow belong in the project's instruction file (`CLAUDE.md`, `AGENTS.md`).

## Layout

| Path | Content |
|---|---|
| `SKILL.md` | the core: standing rules, autonomy boundary, the eight-step loop, the five tiers |
| `references/routing.md` | tiers in full, scoring, overrides, cost math, profiles, budgets |
| `references/prompt-compiler.md` | intent record, master prompt, per-tier worker prompts, Absolute Mode |
| `references/orchestration.md` | execution modes, decomposition, scheduling, contracts, waves, switches |
| `references/recovery-and-qa.md` | failure classes, escalation, drift prevention, validation, reporting |
| `references/lanes.md` | recipes by kind of work |
| `references/model-map.md` | rules for turning tiers into real models on any host |
| `references/host-claude.md` | Claude: install, models, sub-agents, prompt habits |
| `references/host-openai.md` | ChatGPT and Codex: install, models, sub-agents, prompt habits |
| `references/host-other.md` | any other tool: how to build the map and find the mechanics |
| `references/portable-prompt.md` | compact and micro prompts for tools that cannot load skills |
| `scripts/route.py` | scores to tiers, with the override rules |
| `scripts/leftovers.sh` | lists worktrees, branches and processes a run left behind; read-only |

```sh
python scripts/route.py units.json --profile balanced
sh scripts/leftovers.sh <repo> [base-branch]
```

## Keeping it current

The skill names model families (Haiku, Sonnet, Opus; Luna, Sol, Astra), never version numbers, and resolves a family to the latest available version at the moment of use. A new version of a family needs no edit. Only a new or renamed family does, and then only in `references/host-claude.md` or `references/host-openai.md`.

## Status

The two scripts are tested. The skill has not yet been benchmarked on real tasks against a run without it, on any host, so no savings figures are claimed. The numeric thresholds in the override rules are starting values to tune.
