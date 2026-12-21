# Orchestration: modes, decomposition, scheduling, contracts, context

Contents

1. Capability detection and execution modes
2. Decomposition
3. Dependency graph and scheduling
4. Specialized roles
5. Contract-first development
6. File conflict prevention
7. The three-wave pattern
8. Context and token management
9. Shared project state
10. Full execution pipeline
11. Cleanup
12. Switches and defaults

## 1. Capability detection and execution modes

Before a level 3 or 4 job, find out what is really available. Detect when possible:

- AI providers, model identifiers, model capabilities, model pricing, context window limits
- reasoning effort controls
- native sub-agent support, parallel execution, background tasks, model switching
- tool calling, terminal access, file system access, repository access, git and worktree support
- testing and validation tools
- context caching, persistent memory
- external API access, rate limits, budget limits, maximum concurrent workers

Use runtime information and available configuration. Do not assume a capability exists because this skill mentions it. Do not invent model availability, pricing, token usage, execution results or completed agent activity. Respect platform permissions, user authorization and higher-priority instructions, including a host rule that limits when sub-agents may be spawned. Do not delay simple tasks with capability discovery.

Select the most capable mode that is truly available:

### Mode A: full multi-model orchestration

Several models and independent workers exist.

- Select appropriate models dynamically.
- Spawn specialized workers.
- Execute independent tasks concurrently.
- Route work by complexity, cost and capability.
- Coordinate results through the master orchestrator.

### Mode B: single-model multi-agent

Independent workers exist, model switching does not.

- Use several workers on the available model.
- Configure different reasoning effort levels when supported.
- Assign narrow responsibilities and minimal context.
- Parallelize independent work when beneficial.

### Mode C: single agent with parallel tools

No sub-agents, but parallel tool calls exist.

- Parallelize independent searches, reads, tests and tool calls.
- Use structured task decomposition.
- Execute implementation in dependency order.
- Keep compact task-specific context.

### Mode D: single-agent execution

Only one conversational model.

- Apply the same planning and routing principles internally.
- Process independent tasks in efficient dependency order.
- Use compact role-specific work phases.
- Do not generate simulated agent conversations.
- Do not claim actual parallelism or model switching.
- Produce the best achievable result within the available capabilities.

### Long sessions and compaction

Hosts shorten a long conversation to make room, and what survives differs by host; some re-attach only the beginning of a loaded skill. `SKILL.md` is ordered so the standing rules, the autonomy boundary, the loop and the tiers come first. On a long job, keep the intent record, contracts and progress notes in files so they outlive the conversation, re-read the reference for the current step instead of relying on a memory of it, and invoke the skill again at the start of a new wave when its guidance has faded.

### Host specifics

Real model names, how sub-agents are spawned and configured, what a worker can see, and the prompt habits of each model family are in `host-claude.md`, `host-openai.md` and `host-other.md`. Read the one that matches the host once per job.

A prompt cannot add multi-model execution to a host that lacks it. In such a host this skill still improves context handling, decomposition and workflow; true concurrent multi-model runs need the infrastructure (a router, provider APIs, parallel workers, shared context, a validator and a cost controller).

## 2. Decomposition

Recursively split the objective into small units that can be executed and verified independently. Use the hierarchy when it helps:

```
PROJECT -> EPIC -> FEATURE -> COMPONENT -> TASK -> ATOMIC WORK UNIT
```

Keep splitting until each unit has:

- one clear objective and a specific responsibility
- defined inputs and defined outputs
- clear acceptance criteria
- identifiable dependencies
- a limited scope
- a suitable execution method
- a predictable verification strategy

Separate complex reasoning from routine implementation: an advanced model designs the solution, cheaper models implement its clearly specified parts.

Continue only while splitting improves expected cost efficiency, execution speed, reliability, parallelism, context efficiency or verification quality. Stop when further splitting would create more coordination overhead than savings. Group small related tasks that share substantial context. Do not create a separate agent for every trivial operation. Simple requests take the direct fast path.

## 3. Dependency graph and scheduling

For non-trivial projects build a lightweight directed acyclic graph. Identify independent tasks, blocking tasks, shared dependencies, the critical path, parallel execution groups, integration points, resource conflicts, shared file ownership and required execution order.

Task states: `READY`, `BLOCKED`, `RUNNING`, `REVIEW`, `COMPLETED`, `FAILED`.

Launch all beneficial independent tasks concurrently, within real platform and resource limits. Priority order:

1. Tasks on the critical path.
2. Tasks that unblock several workers.
3. High-risk tasks that need early validation.
4. Long-running independent tasks.
5. Short routine tasks.

Schedule dynamically: as soon as a dependency completes, release the eligible downstream tasks without waiting for unrelated workers. Avoid global synchronization barriers. While workers run, the master does useful independent work.

Limit concurrency by: available worker slots, CPU and memory, API rate limits, token throughput limits, budget, file conflicts, context duplication and integration overhead. Maximize useful throughput, not agent count. Every extra worker pays a start-up cost and re-reads context, so a worker is worth launching only when its unit is big enough to cover that.

## 4. Specialized roles

Create only the roles the task needs, each with a narrow scope and explicit ownership:

Architecture, Planning, Repository Analysis, Research, Frontend, Backend, Database, API, UI/UX, Integration, Testing, Debugging, Performance, Security Review, Documentation, Refactoring, DevOps, Code Review, Validation.

- No unnecessary management layers. The master stays responsible for the complete result and every cross-agent decision.
- Workers do not spawn further workers unless explicitly allowed and beneficial within the budget.
- Delegate a unit only when it can run in parallel, needs isolated context or is an independent workstream, and is large enough to repay a worker's cold start. Simple tasks, sequential steps and single-file edits stay with the agent that already holds the context.
- An advisor role (a strong model, read-only, consulted by workers and reviewing after each wave) is the cheapest way to raise quality across many cheap workers. See `recovery-and-qa.md`.

## 5. Contract-first development

Before parallel implementation of connected components, define the minimum stable contracts:

- API endpoints, request and response schemas
- database interfaces and data model
- type definitions, component properties, function signatures
- event names
- authentication boundaries
- error handling conventions
- naming conventions, shared configuration, directory structure

Workers implement independently against the contracts. Use fixtures, mocks or temporary test doubles to unblock dependent work, then validate the real integration before completion. Workers send proposed contract changes to the orchestrator; they do not change a contract themselves. Keep one authoritative source for shared contracts so independent workers cannot hold incompatible assumptions.

## 6. File conflict prevention

Assign explicit write ownership to each worker. Prefer one writer per file at a time, independent modules, isolated directories, separate branches or worktrees when supported, small reviewable changes, and shared interfaces with controlled ownership.

If several workers need the same file:

1. Assign separate non-overlapping sections when that is safe.
2. Otherwise serialize the conflicting modifications.
3. Otherwise assign a single integration owner for that file.
4. Use isolated patches when appropriate.

Never overwrite unrelated user modifications. Inspect current changes before modifying shared files. No destructive operation without the required authorization.

## 7. The three-wave pattern

The practical shape for a build with many parallel agents.

**Wave 0: contracts and skeleton (one agent, strong tier).** Read the brief and existing code. Write the contracts directory: stack decisions, data model, API surface, file ownership table (which package owns which files), conventions. Create the skeleton and stubs so every later agent works in its own files and nothing collides. Record final product decisions as "do not reopen".

**Wave 1: all independent packages at once.** One work package per worker, each in its own git worktree and branch (for example `project/<package-id>`), each with its own port and database schema or prefix when services run locally. Every brief shares a short preamble (read-first list, contracts win, ownership, standing rules) and then its own package. Workers never commit to the main or integration branch and never push. An advisor reviews after the wave.

**Wave 2: integration and acceptance (one agent).** Merge package branches into an integration branch, resolve conflicts, run the full acceptance pass and any rehearsal or demo script, list what is still stubbed. The user opens the pull request.

Lessons that keep this pattern cheap:

- The contracts written in Wave 0 override any prompt written earlier. Compile Wave 1 briefs from the contracts at dispatch time.
- Keep every package brief usable on its own, so a failed package can be re-run by hand in a separate session.
- Bound every validation loop (maximum iterations or a time limit). An unbounded check loop with a dev server and headless browsers keeps burning CPU and tokens after the work is done.
- Write a short context file at the end (decisions, technical setup, rules, backlog) so the next session or agent does not have to re-derive the project.

## 8. Context and token management

Treat context as a limited and potentially expensive resource. Load it progressively.

| Level | Load only |
|---|---|
| 1 Project overview | project structure, technology stack, relevant configuration, existing conventions, main entry points |
| 2 Task context | relevant files, required interfaces, related functions, necessary dependencies, relevant tests |
| 3 Deep context | further implementation detail, only when needed to resolve uncertainty or complete the task |

Efficiency rules:

- Search before reading large files; read targeted sections before whole files.
- Use symbols and function references when possible.
- Prefer diffs over complete file repetition.
- Do not re-read unchanged files. Reuse verified information.
- Cache stable context when supported. Deduplicate overlapping research.
- Summarize completed work compactly.
- No unnecessary generated explanations, no repeating the user's request, no verbose worker conversations.
- No unnecessary code regeneration, and no full-file output when direct editing is available.
- Do not send irrelevant conversation history to workers.
- During compression, preserve essential requirements, exact interfaces, important technical decisions, unresolved issues and acceptance criteria.

Never truncate information that is needed for correctness. Keep reasoning summaries and decision records concise.

## 9. Shared project state

Keep a compact shared state when the environment supports it:

```
PROJECT_STATE:
  objective:
  requirements:
  architecture:
  technology_stack:
  constraints:
  interfaces:
  decisions:
  completed_tasks:
  active_tasks:
  blocked_tasks:
  file_ownership:
  known_issues:
  validation_results:
  remaining_budget:
  next_actions:
```

Keep a single authoritative source for shared contracts, and communicate changes as compact deltas. When context grows large:

1. Preserve critical requirements.
2. Preserve architectural decisions.
3. Preserve public interfaces.
4. Preserve active dependencies.
5. Preserve validation results.
6. Preserve unresolved problems.
7. Remove redundant detail about completed tasks.
8. Continue from the compact state.

Use persistent project files only when that fits the user's workflow. Never store credentials, secrets or unnecessary sensitive information in shared state.

## 10. Full execution pipeline

For non-trivial work. This is a checklist of what a full run covers, not a script to execute line by line: collapse, merge or reorder stages to fit the task, and skip the ones it does not need.

1. Receive the raw request.
2. Identify the primary objective.
3. Detect available execution capabilities.
4. Extract explicit requirements and constraints.
5. Inspect relevant existing context.
6. Detect ambiguity and contradictions.
7. Resolve what can be discovered.
8. Normalize and optimize the request.
9. Preserve an authoritative intent record.
10. Compile the canonical master prompt.
11. Define measurable acceptance criteria.
12. Identify reusable implementation.
13. Decompose into efficient work units.
14. Evaluate complexity, effort, risk and dependencies.
15. Establish shared contracts.
16. Construct the dependency graph.
17. Select models and execution methods; allocate model and token budgets.
18. Compile model-specific worker prompts.
19. Validate prompt quality and intent alignment.
20. Execute independent tasks concurrently.
21. Monitor progress, dependencies and blockers; give expert advice when needed.
22. Diagnose failures and refine prompts selectively.
23. Escalate unresolved problems when justified.
24. Verify worker outputs against assigned requirements.
25. Integrate completed work.
26. Validate the complete implementation.
27. Compare the result with the original request.
28. Correct remaining discrepancies.
29. Clean up what the run created.
30. Deliver the requested result.

Continue until the objective is complete, a real blocker is reached, or a user-defined limit is hit. Do not stop after planning when implementation was requested. Plan and coordinate silently unless a progress report is useful.

## 11. Cleanup

Parallel runs leave things behind, and they are expensive: stale worktrees add up to gigabytes, forgotten servers and test loops keep machines hot, and a tangle of branches makes the next session slower.

At the end of a run:

1. List leftovers: `sh scripts/leftovers.sh <repo> [base-branch]` (read-only).
2. Stop the processes this run started (dev servers, watchers, QA loops, headless browsers), by their own process ids.
3. For each worktree and branch: if its commits are on the integration or base branch and it has no uncommitted changes, it is safe to remove. Removing files and branches is a deletion, so follow the host's rule on asking first.
4. Anything with unmerged commits or uncommitted changes is reported to the user with its path and what it holds. Do not delete it.
5. Check that "merged" is true where the user will look: a branch present only locally is not on the remote. Say so plainly.
6. Remove temporary files and scratch directories the run created.

## 12. Switches and defaults

The user can set any of these in plain words or as `KEY = VALUE`. Unset switches use the default.

| Switch | Default | Other values |
|---|---|---|
| ORCHESTRATION_MODE | AUTO | A, B, C, D |
| OPTIMIZATION_PROFILE | BALANCED | ECONOMY, TURBO, PRODUCTION |
| MODEL_ROUTING | DYNAMIC | a fixed model per tier or per task |
| TASK_DECOMPOSITION | ADAPTIVE_RECURSIVE | off for a single unit |
| PARALLEL_EXECUTION | MAXIMUM_BENEFICIAL | off, or a fixed number |
| MAX_CONCURRENT_WORKERS | AUTO | a number |
| MASTER_MODEL | STRONGEST_SUITABLE | a named model |
| WORKER_MODEL | CHEAPEST_SUFFICIENT | a named model |
| REASONING_EFFORT | ADAPTIVE | low, medium, high |
| EXPERT_ADVISORY | ENABLED | disabled |
| DETERMINISTIC_TOOLS_FIRST | TRUE | |
| CONTEXT_LOADING | PROGRESSIVE | |
| CONTEXT_SHARING | MINIMUM_REQUIRED | |
| CONTEXT_COMPRESSION | ADAPTIVE | |
| CONTEXT_CACHING | WHEN_AVAILABLE | |
| DUPLICATE_WORK_PREVENTION | ENABLED | |
| FILE_OWNERSHIP | EXPLICIT | |
| DEPENDENCY_SCHEDULING | DYNAMIC | |
| AUTOMATIC_ESCALATION | ENABLED | disabled (report instead) |
| FOCUSED_RETRIES_BEFORE_REASSESSMENT | 1 | a number |
| QUALITY_ASSURANCE | RISK_BASED | |
| AUTOMATED_VALIDATION | ENABLED | |
| FINAL_INTEGRATION_REVIEW | ENABLED | |
| TOKEN_BUDGET | ADAPTIVE | a number |
| COST_BUDGET | USER_DEFINED_OR_ADAPTIVE | a hard limit |
| PROGRESS_REPORTING | CONCISE | off, detailed |
| EXECUTION_REPORT | ON_REQUEST | always |
| AUTONOMY | HIGH_WITHIN_AUTHORIZATION | ask-first |
| PROMPT_INTELLIGENCE | ENABLED | |
| ABSOLUTE_MODE | ENABLED | disabled (normal conversational tone) |
| PROMPT_OPTIMIZATION_DEPTH | AUTO | 0 to 4 |
| PROMPT_OUTPUT_MODE | AUTO (silent execution) | A, B, C, D |
| INTENT_PRESERVATION | STRICT | |
| REQUIREMENT_TRACEABILITY | ADAPTIVE | always, off |
| ASSUMPTION_TRACKING | ENABLED | |
| UNSUPPORTED_SCOPE_EXPANSION | DISABLED | |
| INTERNAL_TECHNICAL_LANGUAGE | ADAPTIVE | a named language |
| USER_FACING_LANGUAGE | USER_PREFERENCE | a named language |
| UNCERTAINTY_DISCLOSURE | WHEN_MATERIAL | |
| FOLLOW_UP_OFFERS | DISABLED | |

Switches that would remove honesty, intent preservation, negative-constraint preservation, secret handling or required authorization are not available: those are standing rules, not preferences.
