---
name: delulu
description: Use on any repo for unreasonable, behavior-preserving engineering prompts on a disposable branch (delete half the codebase, make it 100x faster, turn past bugs into property tests, prove/break implicit invariants, expose state machines, or garden agent prose and lints). Not for routine fixes or features.
---

# delulu

Delusional prompting saved as a Skill. Push hard in code on a disposable branch; be strict when verifying.

## Rules

1. **Don't talk yourself out of it.** The user already chose the target. Don't spend the turn arguing the goal is "not worth it," "risky," or bounded by the current architecture. Try it in code until you hit a real wall (physics, spec, or an irreducible core).
2. **Preserve behavior.** No new features, product pivots, or UX rewrites. Keep what the software does intact.
3. **One prompt, one branch (`delulu/<name>`).** Branch from `HEAD` before editing so discarding is `git branch -D`. Never push, merge, deploy, spend money, or touch unrelated dirty files unless asked. If explicitly asked to run multiple prompts, put each in its own isolated worktree/branch (`delulu/<name>`).
4. **Verify honestly.** Keep the real workload, real denominator, equal output, and existing tests green. Prefer stdlib or already-installed tools over new deps. Every new test, property, or lint must have a failing witness that fails on the **assertion/rule itself** (not `ImportError`/`TypeError` from API drift; run mutation checks ephemerally so committed code stays clean). Note any edited paths you couldn't execute (missing optional deps, GPU, browser). Return compact verification receipts, not just a diff.

## Prompts

Default is one prompt. Match the user's request below; if unclear, ask which one to run.

### `halve` — Delete half the codebase without breaking anything
- Inventory source files by LOC and non-blank characters first (exclude tests, vendored code, lockfiles). Don't stop after one small cleanup and declare half can't go.
- Demolition loop across the whole codebase:
  1. Inline single-use functions, wrappers, and shims; tighten call sites.
  2. Collapse micro-files, barrel exports, and speculative interfaces into direct code (long files/functions are fine).
  3. Merge duplicate paths and adapters by co-optimizing shared helpers with callers.
  4. Cut redundant defensive checks where types or callers already guarantee the invariant; enforce invariants at real boundaries with plain assertions.
  5. Flatten deep nesting by merging/inverting conditionals; delete source shims that only exist for tests.
- **No cheating:** No golfing (no one-lining loops/branches, no cramped formatting), no deleting features, tests, or public CLI/script entrypoints (keep thin wrappers when consolidating), and no smuggling complexity into new deps. Report **non-blank chars and avg/max line length** alongside LOC, and separate executable code from literal prose/SQL/UI copy when explaining what stayed.
- **Receipt:** Per-module `src/` table (before/after LOC, delta, %, total non-blank chars, avg/max line length) + test/typecheck/build/parity results + what remained irreducible.

### `100x` — Make the real workload 100x faster at equal output
- Benchmark the real end-to-end workload first (if there are several pipelines, pick the highest-impact user-facing path and say why). Measure cold and warm repeat (p50/p95), plus an **untouched control workload** in paired runs to catch host drift.
- Separate physics/spec limits from self-imposed architecture (serial loops, per-item timers, repeated parsing/allocation, bad data layout, main-thread blocking). Ask what entire category of work can vanish.
- **Layer commits:** Land clean algorithmic/data-layout wins before heavier SIMD/WASM/low-level kernels, recording speedup and LOC/bundle cost per layer so the user can cherry-pick.
- **No cheating:** Prove identical output/precision (digest or brute-force oracle) and verify the fast path actually runs. Report cold and warm separately. Report shifted costs (bundle size, LOC, memory, browser/runtime limits).
- **Receipt:** Reproducible benchmark command + before/after table (cold/warm p50/p95, control, per-layer speedup & cost, output-parity proof).

### `bug-props` — Turn every past bug into a property test
- Scan `git log` broadly (not 2 cherry-picked commits) and group bugfix commits into **root-cause families** (count multi-concern commits honestly by family; note out-of-scope UI/OS hunks).
- Write **property / generative / fuzz tests** covering each family, not replayed examples.
- **Non-vacuity:** Prove each new property fails on its **assertion** against the pre-fix code (use a surgical pre-fix hunk revert when older commits predate current APIs) and passes on HEAD. Fix any live sibling bugs exposed.
- **Receipt:** Coverage table (commits scanned, bugfix candidates, families covered, unclassified clusters) + failing-before / passing-after commands.

### `invariants` — Find implicit invariants; prove them or break them
- Check unwritten laws across **all source languages and subsystems**: concurrency/async lifecycles (liveness, deadlock freedom, linearizability), resource budgets, math/geometry, parser/serializer round-trips, persistence.
- Build an **exhaustive state explorer, bounded model checker, or shrinking fuzzer** against the real implementation (avoid re-implementing transitions in the harness; use TLA+/Lean for core protocols where useful). Keep default test runtime fast (bound default trials or gate exhaustive sweeps behind an env var/script).
- Shrink every failure to the shortest sequence, replay on real code, and fix the root cause (prefer making bad states unrepresentable).
- **No cheating:** State assumptions, bounds, and mock boundaries. Check terminal-state monotonicity alongside reachability (`AG EF`), never wrap invariant assertions in broad `try/catch`, and verify invariants fail when each guard is ephemerally removed.
- **Receipt:** Invariant table (law, scope/assumptions, states/transitions checked, shortest repro command, fix status).

### `states` — Expose implicit state machines without breaking anything
- Target real multi-state lifecycles hidden in loose booleans and flags (`isLoading`, `disposed`, `paused`, `retry`, `pending*`, mutable callback refs) across UI, workers, sessions, and I/O where 2+ flags allow races or illegal states.
- **Don't over-abstract:** Leave single booleans, trivial caches, and counters alone. Keep machines concise and co-located; don't add a heavy `src/state/` framework.
- Replace them with **tagged unions / pure transitions / exhaustive switches** making illegal states unrepresentable. If an existing test used a removed raw-patch backdoor, update only its setup to legal transitions while keeping its assertions, and note it.
- Check finite machines exhaustively for **liveness** (transient states settle or cancel) and **deadlock freedom** (test continuous/hysteresis regimes explicitly).
- **Receipt:** Before/after Mermaid `stateDiagram-v2` charts + transition counts + net `src/` LOC delta + impossible states and live bugs removed.

### `garden` — Replace agent prose, stale comments, and recurring footguns with types, lints, and tests
- Prefer types/APIs → static analysis/lints → runtime/formal tests → minimal judgment-only prose:
  1. **Inventory** agent-facing prose (`AGENTS.md`, `CLAUDE.md`, rules, skills, internal docs — leave user docs like `README.md` alone) and code comments with byte counts.
  2. **Audit guards & convert prose:** Inspect existing linters, CI, and generated docs for escape hatches and vacuous rules (broad allowlists, `# noqa`/`# type: ignore`, drifting mirrors, regex/AST rules matching `0` sites). Classify prose: restates code/types (delete), mechanically enforceable (turn into a type, compiler/boundary check, actionable lint, or generated check, then delete), or genuine judgment (keep terse).
  3. **Weed existing code:** Fix all existing instances of newly banned patterns so future agents copy clean code. Strip stale/workaround/restatement comments, but **keep load-bearing "why" comments** (hardware, driver, browser, math, security quirks).
  4. **Optional blinded ablation** (only when authorized): pre-register a prune rule, compare full vs. trimmed instructions across fresh replicates on real tasks, grade blinded diffs, and delete prose that doesn't earn its keep.
- **Receipt:** Prose & comment byte-reduction table + new/hardened rules (with failing witnesses) + existing instances fixed (+ ablation results if run).

### `custom` — Ad hoc unreasonable engineering constraint
- Run any user-supplied constraint (e.g., *"zero runtime deps"*, *"offline in <10 MB RAM"*, *"single-file build"*) under the same rules: no upfront veto, isolated branch, push to a real wall, verify honestly.

## Output

Lead with the bottom-line result (e.g., `-44% src LOC`, `38x faster cold`, `6 bug families + 2 live bugs fixed`), then:
1. Branch name and commit list.
2. The verification receipt above.
3. Where the real wall was (observed after trying, not guessed upfront).
4. Caveats or risks (unexecuted paths, shifted costs) so the user can merge, cherry-pick, or `git branch -D`.
