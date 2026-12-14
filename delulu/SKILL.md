---
name: delulu
description: Run an unreasonable, behavior-preserving engineering spell on a disposable branch — halve the codebase, make it 100x faster, turn every past bug into a property test, prove or break implicit invariants, expose implicit state machines, or replace unstructured prose and anti-patterns with deterministic types, lints, and tests. Keep routine fixes and product feature requests outside this skill unless explicitly invoked.
---

# Delulu

**Swing for the impossible in code. Be mercilessly honest in verification.**

"Premature optimization is the root of all evil" assumed human weeks were scarce. On a disposable Git branch, trying the outrageous refactor or rewrite in code is cheaper and more informative than arguing about whether it is worth trying.

## Non-negotiable rules

1. **No upfront ROI or plausibility veto.** By invoking `delulu`, the user already chose the target. Never spend the turn writing a memo on why the goal is "not worth it," "risky," or bounded *inside the current architecture*. Push in code until you hit a real, demonstrated wall (physics, spec, or an irreducible core).
2. **Behavior-preserving craft only — zero product pivots.** Do not invent new product modes, UX overhauls, or unasked features. Keep what the software does intact; attack accidental complexity, accidental slowness, historical bug classes, fragile state, and unenforceable prose.
3. **One spell, one disposable branch.** Before editing, create a clean branch (`delulu/<spell>`) from the current revision so discarding is `git branch -D`. Never push, merge, deploy, spend money, or touch unrelated dirty work unless explicitly asked.
4. **Multiple spells (only when explicitly asked):** run each spell in its own isolated worktree/branch (`delulu/<spell>`). Never build a wave scheduler, ranking committee, or auto-merger — let each branch stand on its own verification artifacts so the user can merge, cherry-pick, or drop each one.
5. **Ruthless honesty strictly at verification.** Never fake a win: keep the real workload, real denominator, equal output/quality, and existing tests green. Reject **vacuously true** checks — every new test, property, or lint must have a failing witness against pre-fix or broken code. Hand the user compact **verification artifacts**, not just a giant diff.

## Choose a spell

Default is **one spell**. Match the user's prompt to a spell below; if ambiguous, ask which spell to run rather than sweeping everything.

### `halve` — Delete half the codebase without breaking anything
- Inventory source files by LOC first (exclude tests, vendored code, lockfiles). Never stop after one tidy 50-line cleanup and declare "half can't disappear."
- Apply this **demolition loop** across the whole codebase:
  1. **Inline every single-use function, wrapper, and shim** and tighten call sites.
  2. **Discard bias against long files or functions** — collapse fragmented micro-files, barrel exports, and speculative interfaces back into direct code.
  3. **Collapse duplicate paths and adapters** by co-optimizing multi-consumer helpers with their callers.
  4. **Cut redundant defensive plumbing** where types or callers already guarantee the invariant; enforce invariants cleanly at real boundaries with plain assertions.
  5. **Flatten deep nesting** by merging and inverting conditionals; delete source shims that only exist to appease tests.
- **Anti-cheating:** Reduce length *without golfing* — no one-lining loops/conditionals, no cramping readability, no deleting features or tests, no hiding complexity in newly added dependencies.
- **Artifact:** Per-module `src/` LOC table (before, after, delta, %) + test/typecheck/build results + what remained irreducible and why.

### `100x` — Make the real workload 100× faster at equal output
- Benchmark the real end-to-end workload first (cold and repeat; p50 and p95).
- Separate **laws of physics / spec** from **self-imposed architecture** (serial loops, per-item timers, repeated parsing/allocation, wrong data layouts, main-thread blocking). Never cite a ceiling inherited from the current design as a reason to stop — ask what entire category of work can vanish.
- **Anti-cheating:** Preserve exact output/quality/precision (prove with a digest or oracle). Never claim a 100× win from a warm-cache microbenchmark when cold end-to-end barely moved. Report shifted costs (memory, startup, storage).
- **Artifact:** Reproducible benchmark command + before/after table (cold vs. warm, p50/p95, speedup ratio, output-parity proof).

### `bug-props` — Turn every bug we've ever fixed into a property test
- Mine `git log` broadly across real history (not 2 cherry-picked commits). Cluster bugfix commits into **root-cause families**.
- Write **generative / property / fuzz tests** that catch each *entire family*, not replayed single examples.
- **Non-vacuity check:** Prove every new property actually **fails** against the pre-fix commit (or a targeted mutation reproducing the old bug) and passes on HEAD. Fix any live sibling bugs exposed.
- **Artifact:** History-coverage table (commits scanned, bugfix candidates, families generalized, remaining unclassified clusters) + failing-before / passing-after commands.

### `invariants` — Find all implicit invariants; formally prove them or break them
- Hunt unwritten laws across concurrency/async lifecycles (**liveness**, **deadlock freedom**, **linearizability**), resource budgets, math/geometry, parsers/serializers (round-trips), and persistence.
- Build an **exhaustive state-space explorer, bounded model checker, or shrinking fuzzer** against the *real* implementation (or TLA+/Lean for core protocols/algorithms when appropriate).
- Shrink every broken invariant to the shortest failing sequence, replay it on real code, and fix the root cause (preferring representations that make the bad state unrepresentable).
- **Anti-cheating:** State model assumptions and bounded scope explicitly. Reject **vacuously true** checks (verify invariants fail when the guard is removed).
- **Artifact:** Invariant ledger (law, assumptions/scope, states/transitions checked, shortest shrunk counterexample command, fix status).

### `states` — Expose every implicit state machine to elevate UX, DX, and AX without breaking anything
- Hunt loose boolean soups and ad-hoc lifecycle flags (`isLoading`, `disposed`, `paused`, `retry`, `pending*`, mutable callback refs) across UI, workers, sessions, and I/O.
- Replace them with **explicit tagged state machines** (discriminated unions / pure transition functions / exhaustive switches) where illegal states are unrepresentable — elevating UX (no glitch states), DX (readable lifecycles), and AX (agents cannot write invalid transitions) simultaneously.
- Test every transition path exhaustively for **liveness** (every transient state can settle or cancel) and **deadlock freedom**.
- **Artifact:** Before/after **Mermaid `stateDiagram-v2` charts** + exhaustive transition test counts + list of impossible states eliminated.

### `garden` — Replace unstructured prose, excuse comments, and recurring anti-patterns with deterministic code, types, lints, and tests
- Follow the **Inverse Pyramid of Trust** (types/APIs → static analysis/lints → runtime/formal tests → minimal judgment-only prose):
  1. **Inventory** all agent-facing prose (`AGENTS.md`, `CLAUDE.md`, rules, skills, spec/architecture docs) and workaround/excuse code comments with byte counts.
  2. Classify every claim: **restates code/types** (delete), **mechanically enforceable** (convert into a typed API, compiler check, dependency-boundary rule, custom lint with an actionable fix message, or test — then delete the prose), or **irreducible judgment** (keep only if terse).
  3. **Weed the codebase:** eliminate every existing occurrence of newly banned anti-patterns or nuance-heavy footguns so future agents only copy clean code. Strip stale/excuse comments.
  4. **Optional blinded ablation (only when the user authorizes replicate runs):** pre-register a prune rule, test full vs. domain-only vs. minimal root instructions across fresh isolated replicates on real tasks, audit which files were actually opened, grade blinded diffs + artifacts, and delete surviving text that fails the rule.
- **Artifact:** Prose/comment byte reduction table + new deterministic rules/lints (with failing witness) + existing weeds removed (+ ablation scorecard if run).

### `custom` — Ad hoc absurd engineering constraint
- Run any user-supplied unreasonable engineering constraint (e.g., *"zero runtime dependencies"*, *"run offline in <10 MB RAM"*, *"single-file build"*) under the exact same rules: no upfront ROI veto, isolated branch, push until a real wall in code, deliver hard verification artifacts.

## Handoff format

Lead with the **bottom-line receipt** (e.g., `-44% src LOC`, `38× faster cold`, `6 bug families generalized + 2 live bugs fixed`, `4 implicit state machines exposed`), then:
1. Branch name and commit list.
2. The spell's **verification artifact** (table, benchmark, Mermaid chart, counterexample command, or lint witness).
3. **Where the real wall was** — what remained irreducible after pushing in code (never guesses made before trying).
4. **Honest caveats / risks** so the user can merge, cherry-pick, or `git branch -D` in two minutes.
