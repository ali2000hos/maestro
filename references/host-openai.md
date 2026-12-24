# OpenAI host guide

Invoke Maestro explicitly with `$maestro` in Codex when available. If a chat cannot load skills, use the compact section of [portable-prompt.md](portable-prompt.md).

## GPT family map

Use the [family selection rules](model-map.md#families-not-versions) before choosing a version. This table gives Maestro starting points for selectable workers. Keep pinned settings and verify availability in the actual worker tool.

| Tier | Family or executor | Typical assignment |
|---|---|---|
| T0 | Tools | Run a known test or compare files |
| T1 | Luna | Apply a pattern across many independent files |
| T2 | Sol | Implement an endpoint and its tests |
| T3 | Sol at high effort or Astra | Diagnose a cross-service failure |
| T4 | Astra | Design a shared contract or review a critical change |

For visual reasoning and computer use, consider **Terra** when it meets the tier's requirements. A visual task can still require a separate T4 decision. Check the [OpenAI model catalog](https://developers.openai.com/api/docs/models) for current capabilities and costs.

## Codex subagents

Local Codex can delegate on a direct user request or an applicable instruction in `AGENTS.md` or a skill. Apply the delegation test in step 4 and respect stricter session rules. A prompt-only request leaves the embedded work unexecuted. If delegation is unavailable, use parallel tools when permitted or work sequentially.

### Model and reasoning effort

Check whether the worker tool permits overrides for this context. For isolated workers include relevant project constraints and paths in the brief.

Local Codex resolves model and effort independently. Inspect these sources in descending priority.

1. Custom agent files in `.codex/agents/` or `~/.codex/agents/` override each field they define via `model` and `model_reasoning_effort`.
2. Explicit model or effort requested for this spawn, when supported.
3. The `[agents]` section of project or user `config.toml`, via `default_subagent_model` and `default_subagent_reasoning_effort`.
4. The parent supplies both values when no overrides apply.

If the spawn request or agent defaults select a model and neither supplies effort, use that model's default effort. A custom file that only sets the model keeps the effort resolved before applying the file. Verify the supported levels for the chosen model. See [Codex subagent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents) for details.

Prompt habits change with each model generation. Before writing briefs for GPT workers on a large job, read the prompting section of OpenAI's [latest-model guide](https://developers.openai.com/api/docs/guides/latest-model).

A routing decision applies to this job. Changing persistent agent defaults or provider configuration requires a separate request. When configuration is requested, verify supported keys against the installed version and its documentation.
