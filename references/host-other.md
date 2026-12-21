# Host notes: other tools and models

For Gemini CLI, Cursor, GitHub Copilot, OpenCode, Windsurf and any other agent or model that is not covered by `host-claude.md` or `host-openai.md`.

## Install

- This skill uses the open Agent Skills format (https://agentskills.io/specification): a folder named after the skill, holding `SKILL.md` plus `references/` and `scripts/`. Many agents read it; each looks in its own folders. `.agents/skills/maestro/` inside a repository is the most widely shared location. Check the tool's documentation for its personal folder.
- The open-source `skills` command installs a skill from a GitHub repository into the agents it detects: `npx skills add <owner>/<repo>`, with `-g` for a user-level install and `-a <agent>` to choose agents. It is a third-party tool; review it before use.
- Where the tool cannot load skills, put `portable-prompt.md` into the tool's instruction file (see the table in that file).

## Build the model map

No names are given here on purpose: a wrong model name is worse than none.

1. List the models this tool actually offers, with their real identifiers.
2. Rank them cheap, mid and high by price, or by the vendor's own description when prices are unknown.
3. Map T1 to the cheapest capable one, T2 to the mid one, T3 and T4 to the strongest. With two models, T1 and T2 share the cheap one and T3 and T4 share the strong one.
4. With one model, run mode B, C or D and let the tier set reasoning effort and review depth (table in `model-map.md`).
5. Find out what a worker gets when no model is named. If it inherits the master's model, name the model in every spawn.

## Find the sub-agent mechanics

Before a level 3 job, answer these from the tool's documentation or by a small test:

- Can the agent spawn workers on its own, or only when the user asks?
- Can a worker have its own model and reasoning effort? Where is that set?
- What does a worker see: the conversation, the project instruction file, loaded skills, nothing?
- Do workers run in parallel, and what caps the number?
- Does a worker inherit the parent's permissions and sandbox?

Whatever cannot be confirmed is treated as absent, and the run drops to the next mode.

## Prompt habits that hold across model families

- State the result wanted, the context, the constraints and what counts as done.
- Give the reason behind a rule.
- Keep instructions free of contradictions; current models follow them closely.
- Name exactly which actions need approval and let everything else proceed.
- Use clear section labels in a brief (XML-style tags or Markdown headings) and stay with one style.
- Describe the destination and leave routine choices to the worker, more so the stronger the model.
