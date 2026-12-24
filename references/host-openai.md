# OpenAI host guide

Invoke Maestro explicitly with `$maestro` in Codex when available. If a chat cannot load skills, use the compact section of [portable-prompt.md](portable-prompt.md).

## Resolve the session before delegating

1. Check the current host's instructions, available tools and worker limits. A request to optimize a worker prompt alone does not authorize running it.
2. If spawning is permitted, inspect the worker tool's supported model IDs, effort choices and context inheritance. A model listed by a provider may be unavailable to a specific worker.
3. Keep pinned settings. If a worker inherits full context or has fixed settings, account for that cost and use mode B when appropriate. For isolated workers include applicable project constraints and paths explicitly.
4. Use [model-map.md](model-map.md) to choose among allowed options. Prefer an inexpensive candidate for pattern work, a general model for implementation and stronger reasoning for cross-module decisions. Check required tools and modalities independently of tier.
5. Without workers, use parallel tool calls where permitted or complete the phases sequentially. Report which checks actually ran.

A routing decision applies to this job. Changing persistent agent defaults or provider configuration requires a separate request. When configuration is requested, verify supported keys against the installed version and its documentation.
