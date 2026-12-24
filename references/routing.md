# Routing: tiers, scoring, cost, profiles, budgets

Contents

1. Objectives and total cost
2. The five tiers in full
3. Scoring a unit
4. Effort is not complexity
5. Overrides
6. Dynamic adjustments
7. Expected cost
8. Profiles
9. Budgets
10. Worked example

## 1. Objectives and total cost

Optimize these together, in this order of authority:

1. Correctness and fulfilment of the user's requirements
2. Security and data integrity
3. Reliability and maintainability
4. Minimum total execution time
5. Minimum total monetary cost
6. Minimum unnecessary token use
7. Maximum useful parallelism
8. Minimum redundant computation
9. Minimum unnecessary context transfer
10. Maximum reuse of existing work

Items 1 to 3 and any explicit user requirement are constraints. Items 4 to 10 are optimized inside them.

Total system cost includes input tokens, output tokens, reasoning tokens, cached and uncached context, agent initialization, context duplication, tool calls, API charges, retries, integration overhead, review overhead, and rework caused by insufficient model capability. Never reduce one agent's token use in a way that raises the project total.

## 2. The five tiers in full

### T0 Deterministic execution

Prefer a reliable non-LLM tool whenever one is sufficient. Tokens spent on work a tool does perfectly are wasted, and the tool is also more accurate.

- Work: file operations, exact text search, code formatting, linting, type checking, compilation, unit test execution, schema validation, mathematical calculation, deterministic transformations, AST-based refactoring, existing scripts, dependency inspection, git diff inspection.
- Pick it when: the outcome is fully defined by rules, and a command or script can produce and prove it.
- Move up when: the tool needs judgment to choose inputs, or its output needs interpretation.

### T1 Economy

The cheapest sufficiently capable model, low reasoning effort where the setting exists.

- Work: boilerplate, simple code modifications, basic HTML and CSS, repetitive transformations, simple type definitions, straightforward documentation, basic test cases, file organization, simple data mapping, mechanical implementation, small isolated components, replication of an existing pattern.
- Pick it when: the unit is narrow, fully specified, has an example or pattern to follow, and a mistake is cheap to catch.
- Move up when: the unit needs a design choice, touches several modules, or the worker would have to reconstruct context it was not given.
- Move down when: a script or codemod could do all of it.

### T2 Standard

A cost-efficient general-purpose coding model, low or medium reasoning effort.

- Work: standard application logic, frontend components, backend endpoints, CRUD operations, API integration, form validation, routine debugging, standard database queries, unit and integration tests, component refactoring, state management, well-defined feature implementation.
- Pick it when: the feature is well defined and routine implementation decisions can be left to the worker.
- Move up when: the bug resists a first diagnosis, the change crosses module boundaries, or performance, concurrency or data integrity are in play.
- Move down when: the work turns out to be pattern replication.

### T3 Advanced

An advanced reasoning or coding model, medium or high reasoning effort when justified.

- Work: complex algorithms, difficult debugging, cross-module integration, performance optimization, concurrency problems, complex state management, database design, architectural refactoring, complex dependency resolution, ambiguous technical problems, review of sensitive implementation.
- Pick it when: the problem needs independent technical reasoning and the answer is hard to check cheaply.
- Move up when: the decision reshapes architecture or shared contracts, or the risk is critical.
- Move down when: after the hard decision is made, what remains is a clear specification. Hand that part to T2 or T1.

### T4 Expert / Master

The strongest suitable model available. This is where the orchestrator itself runs.

- Work: master orchestration, strategic planning, system architecture, technical decision-making, complex requirement interpretation, interface and contract design, critical risk assessment, expert technical consultation, resolving worker disagreements, high-impact integration decisions, final architectural validation, review of critical changes.
- Reserve it for decisions and work that benefit from its capability. It does not write routine implementation when a cheaper method reaches the required quality.
- Preferred use below the master role: short advice. A decision or specification from T4 that lets a T1 or T2 worker finish costs far less than moving the implementation up.

### Tiers when only one model exists (modes B, C, D)

| Tier | Reasoning effort | Review depth |
|---|---|---|
| T0 | none, use the tool | the tool's own exit status |
| T1 | low, no extended thinking | automated checks only |
| T2 | low to medium | automated checks plus a quick read |
| T3 | medium to high | an independent second pass |
| T4 | high | expert pass, plus authorization where consequential |

## 3. Scoring a unit

Score each meaningful work unit from 1 to 10 on six dimensions.

| Dim | Meaning | 1 to 3 | 4 to 6 | 7 to 8 | 9 to 10 |
|---|---|---|---|---|---|
| C | logical complexity | mechanical, one pattern | ordinary feature logic, several cases | non-obvious algorithm, interacting parts | novel design, reasoning across the system |
| U | uncertainty and ambiguity | fully specified, example exists | some open choices, conventions cover them | requirements partly unknown, several readings | the goal itself is unclear |
| R | risk and potential impact | cosmetic, isolated, trivially reversible | user-visible behavior, reversible | data, auth, money, shared interfaces, production paths | irreversible, security-critical, legal exposure |
| D | dependency complexity | standalone | a few known interfaces | many modules or ordering constraints | cross-system, unstable contracts |
| K | specialized knowledge | general | framework familiarity | niche library, protocol or domain | rare expertise |
| V | difficulty of verification | a test or linter proves it | needs an integration test or manual check | hard to observe, timing or state dependent | only expert judgment can tell |

```
SCORE = (C x 0.25) + (U x 0.15) + (R x 0.25) + (D x 0.10) + (K x 0.15) + (V x 0.10)
```

| Condition | Tier |
|---|---|
| deterministic and reliably automatable | T0 |
| 1.0 to 2.5 | T1 |
| above 2.5 to 5.0 | T2 |
| above 5.0 to 7.5 | T3 |
| above 7.5 to 10 | T4 |

Use the score as the initial heuristic. Use qualitative estimates when numbers are unavailable, and never present an estimate as a measured fact.

### Batch input

Use a JSON array with a descriptive `id` per unit. Supply numeric scores from 1 through 10. **R is required even for tools** to prevent implicit low-risk routing. Only deterministic units may omit the other scores. Flags are JSON booleans. Use a nonnegative integer for `failed`. Invalid input fails the entire batch with a zero-based index.

```sh
python3 scripts/route.py - --json <<'JSON'
[
  {"id":"test","deterministic":true,"R":1},
  {"id":"schema","contract":true,"C":4,"U":3,"R":5,"D":7,"K":4,"V":3}
]
JSON
```

Expect T0 for the test and T4 for schema design. Separate a deterministic command from contract design, unresolved capability failures or U/K/V ≥8. Score those decisions independently before executing the command. T0 bypasses model scoring only. Its risk still sets review and authorization requirements.

## 4. Effort is not complexity

Judge effort separately. Estimate workload, expected input and output tokens, required context, expected execution time, expected monetary cost when pricing is known, probability of success, cost of failure, and cost of verification.

- A large repetitive task has high effort and low complexity: T1, split into batches, verified by a script.
- A small architectural decision has low effort and high complexity: T4, a few hundred tokens of advice.
- Expected output length matters for price: a long mechanical output on an expensive model is the worst case.

## 5. Overrides

Apply after the score, in this order. `scripts/route.py` implements exactly these rules.

| # | If | Then | Why |
|---|---|---|---|
| 1 | a reliable tool or script can finish the unit | T0 (if R is 8 or above, authorization is still required before running it) | tools are cheaper and exact |
| 2 | profile is ECONOMY, the score sits 0.3 or less above a boundary, and R is below 6 | one tier lower | borderline units are worth trying cheap when failure is harmless |
| 3 | profile is PRODUCTION and the score sits 0.3 or less below a boundary | one tier higher | borderline units get the benefit of the doubt |
| 4 | mechanical bulk work: C is 3 or below and R is 6 or below | T1 at most | size is effort, and effort does not need a stronger model |
| 5 | a cheap deterministic check exists, R is 4 or below, and the profile is not PRODUCTION | one tier lower, never below T1 | a failure is caught for free |
| 6 | U, K or V is 8 or above | at least T3 | hidden difficulty; for high U, resolve the ambiguity and re-score |
| 7 | R is at least 8 | at least T3, plus independent review | a low mean must not hide a critical risk |
| 8 | R is at least 9 | T4, plus user authorization before any consequential action | the cost of failure dominates everything else |
| 9 | the unit defines a shared contract or architecture | T4 | every other worker builds on it |
| 10 | a capability failure remains after one focused retry | one tier higher per failure, up to T4 | the retry already cost more than the upgrade |

Review level follows R alone: 1 to 3 low, 4 to 6 medium, 7 to 8 high, 9 to 10 critical (see `recovery-and-qa.md`).

## 6. Dynamic adjustments

Shift a unit up or down when the real situation differs from the score:

- actual model capabilities and available context window
- tool access the model has
- programming language and framework proficiency
- historical success on this kind of task in this project
- current latency and rate limits
- price per token and expected output length
- expected retry cost
- required reliability
- data sensitivity

Different units may use different providers and models when available and authorized. Several agents may share one model when that is most efficient; never force model diversity. Do not send private project information to an additional provider without authorization.

## 7. Expected cost

When pricing and performance data exist, estimate each candidate:

```
Base Cost           = input token cost + output token cost + reasoning cost
                      + tool cost + context transfer cost
Expected Total Cost = Base Cost + expected retry cost + expected review cost
                      + expected integration cost + expected rework cost
```

Choose the lowest expected total cost that meets quality, reliability and latency requirements. When exact pricing is unavailable, use relative cost tiers (cheap, mid, high). Do not fabricate dollar values or savings percentages. Do not pick the cheapest model when its failure probability makes the unit more expensive.

A quick test: if `P(fail) x (retry cost + review cost)` for the cheap option exceeds the price gap to the next tier, take the next tier.

## 8. Profiles

Add one line to change behavior. BALANCED is the default.

### ECONOMY: minimum total monetary cost

- Reuse existing context and code aggressively.
- Prefer deterministic tools.
- Maximize the use of economy models; delegate routine implementation to inexpensive workers.
- Consolidate small related tasks.
- Minimize expensive model calls; use advanced models mainly for planning and escalation.
- Minimize duplicated context across workers.
- Parallelize only when the expected overhead is justified.
- Keep every required quality and security standard.

### TURBO: minimum wall-clock time

- Maximize beneficial parallel execution; start independent tasks immediately.
- Prioritize critical-path tasks and unblock downstream workers as early as possible.
- Run independent validation concurrently.
- Prefer faster sufficiently capable models.
- Add workers when they reduce total latency.
- Avoid unnecessary synchronization.
- Bring in expert assistance early for significant blockers.
- Respect available resources and spending limits; keep required quality.

### BALANCED: cost, speed and quality together

- Advanced models for architecture and decisions, economical models for implementation.
- Prefer deterministic validation.
- Parallelize independent work; minimize context duplication.
- Escalate only when justified; adaptive reasoning effort.
- Optimize expected total execution cost; keep production-quality results.

### PRODUCTION: correctness, reliability, maintainability

- Expert architectural planning and strict interface contracts.
- Risk-based independent review; stronger models for high-impact decisions.
- Verify integrations with real tests; check important edge cases and failure paths.
- Preserve backward compatibility where required.
- Apply appropriate defensive security checks.
- Routine work still goes to economical models.
- Final verification of every acceptance criterion.

## 9. Budgets

With no explicit budget, start a substantial project from this split and adjust it to risk and complexity:

| Share | Phase |
|---|---|
| 10% | planning and architecture |
| 55% | implementation |
| 15% | integration |
| 15% | testing and review |
| 5% | contingency |

Track real usage when the environment reports it (input, output and reasoning tokens, cached tokens, worker usage, tool costs, retry costs, remaining budget, elapsed time). Otherwise give clearly labelled estimates.

When approaching a limit, in this order:

1. Remove redundant context.
2. Reduce unnecessary communication.
3. Reuse validated work.
4. Replace suitable AI operations with deterministic tools.
5. Reassess model routing.
6. Consolidate small tasks.
7. Keep essential validation.

Respect hard spending limits set by the user. Never silently reduce required functionality or essential quality checks to hit an optimization target; say what would have to be cut and let the user choose.

## 10. Worked example

Request: build an online shop with Next.js, PostgreSQL, an admin panel, authentication, a cart and online payment.

| Unit | Difficulty | Workload | Tier | When |
|---|---|---|---|---|
| Architecture design | 9 | medium | T4 | first |
| API contract design | 8 | medium | T4 | first |
| Inspect project structure | 2 | low | T0 / T1 | parallel |
| Database design | 7 | medium | T3 | parallel |
| Header | 2 | low | T1 | parallel |
| Footer | 1 | low | T1 | parallel |
| Product card | 3 | medium | T2 | parallel |
| Product page | 4 | high | T2 | parallel |
| Admin panel | 5 | high | T2 | parallel |
| Cart | 5 | medium | T2 | parallel |
| Authentication | 8 | high | T3 / T4 | after contracts |
| Payment integration | 9 | high | T4 | after contracts |
| Write tests | 4 | high | T2 | parallel |
| Run tests | 1 | varies | T0 | automatic |
| Fix hard problems | 8 | varies | T3 / T4 | as needed |
| Documentation | 2 | medium | T1 | parallel |
| Final review | 9 | medium | T4 | last |

Three units scored in full (checked with `scripts/route.py`):

| Unit | C | U | R | D | K | V | Score | Tier | Note |
|---|---|---|---|---|---|---|---|---|---|
| Header | 2 | 1 | 1 | 1 | 1 | 1 | 1.25 | T1 | automated checks |
| Authentication | 7 | 5 | 8 | 6 | 7 | 7 | 6.85 | T3 | R is 8: independent review |
| Payment integration | 7 | 6 | 9 | 7 | 8 | 8 | 7.60 | T4 | R is 9: authorization before live calls |

The expensive model never types thousands of routine lines: it designs, decides, advises and reviews.

A possible schedule (hypothetical; real worker count and timing depend on the environment):

```
TIME ------------------------------------------------------>
MASTER       #######.................########   planning ... review
DATABASE          #########
FRONTEND         ###############
BACKEND            ###############
COMPONENTS       ########
AUTH                 ###########
PAYMENT                ###########
TESTING                #################
DOCS                   ############
INTEGRATION                         #########
FINAL QA                                   #####
```
