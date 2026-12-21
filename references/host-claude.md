# Host notes: Claude (Claude app, Claude Code, Claude API)

Checked against Anthropic's documentation on 2026-12-21. Models are named here by family alias only, never by version, so this file stays valid when a new version ships.

## Install and invoke

- Claude Code: the folder goes in `~/.claude/skills/maestro/` (all projects) or `.claude/skills/maestro/` inside a repository (shared through git). Invoke with `/maestro`.
- Claude app: add the packaged `maestro.skill` file (a zip of the folder) as a skill.
- The skill can trigger from its description. For a large job, invoking it by name at the start is more reliable.
- After a long session is compacted, Claude Code re-attaches only the first 5,000 tokens of an invoked skill. `SKILL.md` is ordered so the rules, the autonomy boundary and the tiers come first. Invoke the skill again at the start of a new wave when its guidance has faded.

## Tiers to models

| Tier | Executor |
|---|---|
| T0 | tools: shell commands, file read and search, test runners, linters, formatters, scripts |
| T1 | the latest Haiku (alias `haiku`) |
| T2 | the latest Sonnet (alias `sonnet`) |
| T3 | the latest Opus (alias `opus`) |
| T4 | the strongest family the session offers: the latest Fable (alias `fable`) when listed, otherwise the latest Opus; also the advisor |

Use the family alias wherever the host accepts one; it follows the current version on its own. Where a full model ID is required, resolve it with the rules in `model-map.md` ("Families, not versions") and do not write a version from memory.

Effort, per Anthropic's guidance for its strongest model: `high` is the default, `medium` suits interactive work, `low` suits quick, well-specified or high-volume units, and `xhigh` or `max` are worth their cost only where a gain has been measured. To make a model think less, lower the effort; a line asking it to answer directly does not do that.

## Sub-agents in Claude Code

- **Pass the model every time a T1, T2 or T3 worker is spawned.** A sub-agent with no model set runs on the model of the conversation that started it, so an unset model puts every worker on the master's price. This is the largest cost leak in an orchestrated run.
- The per-invocation model takes an alias (`haiku`, `sonnet`, `opus`, `fable`) and overrides the definition file. A definition file's `model` field accepts an alias, a full model ID, or `inherit`.
- Reusable workers and advisors are definition files in `.claude/agents/` (this project) or `~/.claude/agents/` (all projects). A read-only advisor is a definition whose tools are limited to reading and read-only commands.
- A sub-agent starts fresh: its own system prompt, the task message, the project's `CLAUDE.md` files and a git status snapshot. It does not see the conversation, invoked skills or files already read. So every brief is self-contained, and project-wide rules that all workers must follow belong in `CLAUDE.md`, where each worker loads them.
- Sub-agents spawned from the main conversation can run concurrently in the background. Nesting is allowed by default; keep workers from spawning workers unless the plan calls for it.
- Where the host restricts spawning sub-agents to explicit user requests, run mode C and say so if the user expected parallel workers.

## Prompt habits that work with Claude models

Applies when Claude is the master and when a brief is written for a Claude worker.

- State the instruction and the reason behind it. Claude generalizes from the reason, so one explained rule covers cases a bare rule misses.
- Separate instructions, context, examples and input data with XML-style tags when a brief mixes them.
- Write approvals precisely. "Ask before deleting files" works better than a bare "never", which is read as absolute, and a vague rule such as "check before anything external" makes the model hold back routine work.
- Claude models delegate readily once a prompt invites it. Say when a sub-agent is worth its cost (parallel, isolated context, independent workstream) and avoid a standing "always delegate" line.
- Do not show a token budget to the model. Set effort instead; Anthropic reports that removing budget text lowered cost.
- On long tasks say to keep going through ordinary obstacles and to stop only for real blockers, and ask for an opening line and short updates, because the strongest model can run many tool calls in silence or end a turn early.
- Avoid over-prompting (stacked emphasis, "if in doubt use the tool"). Current models are proactive and over-apply such lines.
- Ask for a final report that a reader without the session can follow.

These habits were described for the generation current on the check date. The general prompting page below links a guide for each current model; read the one for a new generation before trusting this list.

## Sources

- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
