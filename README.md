# ![Maestro — Universal AI Orchestrator](.github/assets/maestro.jpg)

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
git archive --format=zip --prefix=maestro/ -o ../maestro.skill HEAD SKILL.md LICENSE scripts references
```

## Use

Invoke Maestro explicitly for coordinated work. For a prompt rewrite, state whether the agent should also execute it. Maestro uses the host's available controls and respects pinned settings. Without workers it can still plan dependencies and verify each result.

For example, try “Plan and implement a CSV export without changing the existing API. Split UI and backend work if supported. Verify both together.” For prompt-only work, try “Rewrite this as a worker brief. Return only the prompt.”

## Layout

| Path | Content |
|---|---|
| `SKILL.md` | the core: standing rules, authorization rules, the eight-step loop, the five tiers |
| `references/routing.md` | tiers in full, scoring, overrides, cost math, profiles, budgets |
| `references/prompt-compiler.md` | intent record, master prompt, per-tier worker prompts, Absolute Mode |
| `references/orchestration.md` | execution modes, decomposition, scheduling, contracts, waves, switches |
| `references/recovery-and-qa.md` | failure classes, escalation, drift prevention, validation, reporting |
| `references/lanes.md` | recipes by kind of work |
| `references/model-map.md` | rules for turning tiers into real models on any host |
| `references/host-claude.md` | Claude: install, models, sub-agents, prompt habits |
| `references/host-openai.md` | OpenAI: GPT family map, Codex sub-agents, model and effort resolution |
| `references/host-other.md` | any other tool: how to build the map and find the mechanics |
| `references/portable-prompt.md` | compact and micro prompts for tools that cannot load skills |
| `scripts/route.py` | scores to tiers, with the override rules |
| `scripts/leftovers.sh` | lists worktrees, branches and processes a run left behind; read-only |
| `tests/test_maestro.py` | tests for both scripts |
| `LICENSE` | CC BY-NC 4.0 |

```sh
python3 scripts/route.py units.json --profile balanced --json
sh scripts/leftovers.sh . main
python3 -m unittest discover -s tests -v
```

See the [batch example](references/routing.md#batch-input). Existing callers must supply numeric `R` even for deterministic tools and use JSON booleans for flags. The inventory reports clean, dirty or unknown status and omits process arguments. It cannot determine which resources belong to a run.

## Status

The two scripts are tested. The skill has not yet been benchmarked on real tasks against a run without it, on any host, so no savings figures are claimed. The numeric thresholds in the override rules are starting values to tune.

## License

Maestro is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The full text is in [LICENSE](LICENSE).

- You may use, copy, share and adapt it for personal and other non-commercial purposes.
- You must give credit: name "Maestro by ali2000hos", link to this repository and to the license, and say whether you changed anything.
- You may not use it for commercial purposes. Commercial use needs prior written permission from the author.
