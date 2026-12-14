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
5. **Ruthless honesty strictly at verification.** Never fake a win: keep the real workload, real denominator, equal output/quality, and existing tests green. Prefer stdlib or already-installed tools over adding dependencies. Reject **vacuously true** checks — every new test, property, or lint must have a failing witness that fails on the **assertion/rule itself** (never count `ImportError`/`TypeError` from pre-fix API drift as non-vacuity; run mutation witnesses ephemerally so committed code stays clean). Explicitly report any edited paths unexecuted due to missing optional deps, GPU, or browser runtimes. Hand the user compact **verification artifacts**, not just a giant diff.

## Choose a spell

Default is **one spell**. Match the user's prompt to a spell below; if ambiguous, ask which spell to run rather than sweeping everything.

### `halve` — Delete half the codebase without breaking anything
- Inventory source files by LOC and non-blank characters first (exclude tests, vendored code, lockfiles). Never stop after one tidy 50-line cleanup and declare "half can't disappear."
- Apply this **demolition loop** across the whole codebase:
  1. **Inline every single-use function, wrapper, and shim** and tighten call sites.
  2. **Discard bias against long files or functions** — collapse fragmented micro-files, barrel exports, and speculative interfaces back into direct code.
  3. **Collapse duplicate paths and adapters** by co-optimizing multi-consumer helpers with their callers.
  4. **Cut redundant defensive plumbing** where types or callers already guarantee the invariant; enforce invariants cleanly at real boundaries with plain assertions.
  5. **Flatten deep nesting** by merging and inverting conditionals; delete source shims that only exist to appease tests.
- **Anti-cheating:** Reduce length *without golfing* — no one-lining loops/conditionals, no cramping readability, no deleting features, tests, or public CLI/script entrypoints (keep thin wrappers if consolidating), and no hiding complexity in newly added dependencies. Pair LOC with **non-blank character count and avg/max line length** so genuine deletion is visibly separated from line-packing. Separate executable code from irreducible literal prose/SQL/UI copy when explaining the wall.
- **Artifact:** Per-module `src/` table (before/after LOC, delta, %, plus total non-blank chars & avg/max line length) + test/typecheck/build/golden-parity results + what remained irreducible and why.

### `100x` — Make the real workload 100× faster at equal output
- Benchmark the real end-to-end workload first (if the repo has several pipelines, pick the highest-impact user-facing hot path and state why). Measure cold and warm repeat (p50 and p95), and include an **untouched control workload** in paired runs to catch host frequency/core-scheduling drift.
- Separate **laws of physics / spec** from **self-imposed architecture** (serial loops, per-item timers, repeated parsing/allocation, wrong data layouts, main-thread blocking). Never cite a ceiling inherited from the current design as a reason to stop — ask what entire category of work can vanish.
- **Commit in cherry-pickable layers:** land clean algorithmic/data-layout wins in their own commit(s) *before* heavier low-level/SIMD/WASM kernels, and record the speedup and LOC/bundle cost of each layer so the user can take either the lean win or the full swing.
- **Anti-cheating:** Preserve exact output/quality/precision (prove with a digest or brute-force oracle, and verify the new fast path actually executes). Report cold and warm separately — never headline a warm-cache microbenchmark as 100× cold. Report shifted costs (bundle size, LOC, memory, runtime limits such as browser main-thread WASM caps).
- **Artifact:** Reproducible benchmark command + before/after table (cold vs. warm, p50/p95, untouched control, per-layer speedup & LOC/bundle cost, output-parity proof).

### `bug-props` — Turn every bug we've ever fixed into a property test
- Mine `git log` broadly across real history (not 2 cherry-picked commits). Cluster bugfix commits into **root-cause families** (count multi-concern review commits honestly by family and note out-of-scope UI/OS hunks).
- Write **generative / property / fuzz tests** that catch each *entire family*, not replayed single examples.
- **Non-vacuity check:** Prove every new property fails on its **assertion** against the pre-fix commit (use a surgical pre-fix hunk revert when older commits predate current imports/APIs) and passes on HEAD. Fix any live sibling bugs exposed.
- **Artifact:** History-coverage table (commits scanned, bugfix candidates, families generalized, remaining unclassified clusters) + failing-before / passing-after commands.

### `invariants` — Find all implicit invariants; formally prove them or break them
- Hunt unwritten laws across **all source languages and subsystems** in the repo (not just the primary runtime): concurrency/async lifecycles (**liveness**, **deadlock freedom**, **linearizability**), resource budgets, math/geometry, parsers/serializers (round-trips), and persistence.
- Build an **exhaustive state-space explorer, bounded model checker, or shrinking fuzzer** against the *real* implementation (avoid re-implementing production transitions in the harness, or use TLA+/Lean for core protocols/algorithms). Keep default test-suite runtime snappy (bound default trials or gate exhaustive sweeps behind an env var/script).
- Shrink every broken invariant to the shortest failing sequence, replay it on real code, and fix the root cause (preferring representations that make the bad state unrepresentable).
- **Anti-cheating:** State model assumptions, bounded scope, and mock boundaries explicitly. Check terminal-state monotonicity alongside reachability (`AG EF`), never wrap invariant assertions inside broad `try/catch` blocks, and reject **vacuously true** checks (prove invariants fail when each guard is ephemerally removed).
- **Artifact:** Invariant ledger (law, assumptions/scope, states/transitions checked, shortest shrunk counterexample command, fix status).

### `states` — Expose every implicit state machine to elevate UX, DX, and AX without breaking anything
- Hunt **genuine multi-state lifecycles** disguised as loose boolean soups and ad-hoc flags (`isLoading`, `disposed`, `paused`, `retry`, `pending*`, mutable callback refs) across UI, workers, sessions, and I/O — places where 2+ interacting flags admit real races or illegal combinations.
- **Do not over-abstract:** Leave single booleans, trivial local caches, and numeric accumulators alone. Keep state machines concise and co-located; a good `states` pass makes lifecycles *clearer and tighter*, not an enterprise `src/state/` framework that balloons `src/` LOC.
- Replace targeted flag soups with **explicit tagged state machines** (discriminated unions / pure transition functions / exhaustive switches) where illegal states are unrepresentable — elevating UX, DX, and AX simultaneously. If an existing test calls a raw partial-patch backdoor you removed, update only that test's setup to legal transitions while preserving every assertion, and note it in caveats.
- Verify every finite machine exhaustively for **liveness** (every transient state settles or cancels) and **deadlock freedom** (and test continuous/hysteresis regimes explicitly where present).
- **Artifact:** Before/after **Mermaid `stateDiagram-v2` charts** + exhaustive transition counts + net `src/` LOC delta + list of impossible states and live bugs eliminated.

### `garden` — Replace unstructured prose, excuse comments, and recurring anti-patterns with deterministic code, types, lints, and tests
- Follow the **Inverse Pyramid of Trust** (types/APIs → static analysis/lints → runtime/formal tests → minimal judgment-only prose):
  1. **Inventory** agent-facing prose (`AGENTS.md`, `CLAUDE.md`, rules, skills, internal spec/architecture docs — leave user/marketing docs like `README.md` untouched) and code comments with byte counts.
  2. **Audit existing guards & convert prose:** inspect existing linters, CI checks, and generated docs for **escape hatches and vacuous rules** (broad allowlists, `# noqa`/`# type: ignore`, hardcoded mirrors that drift, or regex/AST rules that match `0` real sites). Classify every prose claim: **restates code/types** (delete), **mechanically enforceable** (convert into a typed API, compiler check, dependency-boundary rule, actionable lint rule, or generated-from-code check — then delete the prose), or **irreducible judgment** (keep only if terse).
  3. **Weed the codebase:** eliminate every existing occurrence of newly banned anti-patterns or nuance-heavy footguns so future agents only copy clean code. Strip stale/workaround/restatement comments, while **explicitly preserving load-bearing "why" comments** (hardware, driver, browser, math, and security quirks).
  4. **Optional blinded ablation (only when the user authorizes replicate runs):** pre-register a prune rule, test full vs. domain-only vs. minimal root instructions across fresh isolated replicates on real tasks, audit opened files, grade blinded diffs + artifacts, and delete surviving text that fails the rule.
- **Artifact:** Agent-prose & comment byte reduction table + new/hardened deterministic rules (with non-vacuous failing witnesses) + existing weeds removed (+ ablation scorecard if run).

### `custom` — Ad hoc absurd engineering constraint
- Run any user-supplied unreasonable engineering constraint (e.g., *"zero runtime dependencies"*, *"run offline in <10 MB RAM"*, *"single-file build"*) under the exact same rules: no upfront ROI veto, isolated branch, push until a real wall in code, deliver hard verification artifacts.

## Handoff format

Lead with the **bottom-line receipt** (e.g., `-44% src LOC`, `38× faster cold`, `6 bug families generalized + 2 live bugs fixed`, `4 implicit state machines exposed`), then:
1. Branch name and commit list.
2. The spell's **verification artifact** (table, benchmark, Mermaid chart, counterexample command, or lint witness).
3. **Where the real wall was** — what remained irreducible after pushing in code (never guesses made before trying).
4. **Honest caveats / risks** (including any unexecuted runtime paths or shifted costs) so the user can merge, cherry-pick, or `git branch -D` in two minutes.
