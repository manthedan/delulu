# Schedule one wave at a time

Use for a campaign with multiple implementation bets. Discovery can overlap on one stable baseline. Decide who can edit only after seeing the proposals. One coordinator owns the campaign record and admits writers. The planner checks declared constraints. Use the [local journal](journal.md) to track owners, compare actual writes and preserve evidence in a Git checkout. Neither tool locks files, starts agents or grants permissions.

## Rank the proposals

Extend each finalist with its tested revision, prerequisites, resources and status. Record actual read and write paths, shared assumptions (for example `@cache-key`), and scarce resources such as a shared build directory. Count the effect on other consumers even when two worktrees have separate files. Check that the declared scope covers generated artifacts, configuration and tests.

| Mode | Admission rule | Example |
| --- | --- | --- |
| Parallel | No writer can change another bet's inputs, outputs or verified prerequisites. Shared reads are fine. | An isolated formatting fix and an unrelated test generator. |
| Dependent | A prerequisite must be verified. Reassess the proposal on that result before assigning it. | Measure a hot path after replacing the underlying representation. |
| Exclusive | Drain all writers, assign one owner and keep the rest waiting until integration and verification finish. | Delete half the codebase, replace a shared architecture or change a global contract. |

Scope determines the mode. A small local deletion can run alongside unrelated work. A one-line format change may require exclusivity. Use `*` for project-wide or unknown impact. If the user specifies an order, encode it with `after`. Otherwise rank safeguards first, structural changes before dependent tuning, then select by expected impact. Reconsider rank each round.

## Compute the next wave

From the skill directory, pass a snapshot on stdin to [schedule.py](../scripts/schedule.py) or pass its file path. Python 3.9+ is sufficient. For a read-only task keep the plan in memory. If the tool is unavailable, apply the same rules manually. This example models a project-wide simplification.

```json
{
  "base":"A",
  "slots":2,
  "bets":[
    {"id":"guards","at":"A","reads":["@results"],"writes":["tests/parity"]},
    {"id":"labels","at":"A","reads":["@language"],"writes":["ui/labels"]},
    {"id":"simplify","at":"A","reads":["@results"],"writes":["*"],"after":["guards"],"exclusive":true},
    {"id":"speed","at":"A","reads":["@results"],"writes":["src/search"],"after":["simplify"]}
  ]
}
```

Use `python3 scripts/schedule.py --root "$PROJECT" plan.json` with your own ranked bets. For live work always specify the project root. This checks both symlink spellings and resolved paths, including missing leaves under an aliased directory. Paths resolving outside the root are rejected. Without a root, historical plans use string comparisons only. Check hard links, mount aliases and shared external resources manually. The example first admits guards and labels. Set `slots` to the number of authorized writers within the remaining budget. Use one when working solo. Use canonical project-relative paths without globs, aliases or trailing slashes. Parent directories cover descendants. Matching ignores case and normalizes equivalent Unicode spellings. Use consistent shared names beginning with `@`. Every bet needs explicit reads and nonempty writes. Optional `record` holds the proposal, owner, evidence and verdict.

## Interpret the plan

- `reads` and `writes` cover implementation. Declare generated files and directories in `outputs` to reserve them like writes. Include semantic changes such as `@cache-key` in writes and corresponding consumers' reads.
- Put inputs used **only after writers stop** in `verify_reads`. For example, the renderer may be needed to verify physics parity without being needed to implement simulation code. Those inputs still invalidate evidence. Run checks serially on the combined result before admitting consumers. Keep genuine implementation dependencies in reads, including any inputs needed to trust a prerequisite during editing.
- `wave` honors rank. `alternative` suggests a larger compatible set when a different starting writer helps. It is a heuristic. Pick one set. Reordering must respect dependencies, exclusivity and the user's priorities.
- `critical_path` estimates the longest remaining prerequisite chain in steps, or in minutes if every outstanding bet gives a positive integer `minutes` estimate. It ignores resource contention, failed prerequisites, review time and retries. Use it to spot bottlenecks.
- `why` explains holds, conflicting resources and stale evidence. Follow dependency chains to the original changed input before adjusting scope.

## Execute, verify, repeat

1. Check the real baseline including uncommitted changes. Dispatch only the chosen wave, in isolated workspaces or strictly disjoint scopes. Mark its members `active` together. If scope expands, pause before crossing ownership boundaries. Treat concurrent benchmarks as suspect.
2. A `hold` freezes new dispatch. On failure, cancellation or lost ownership mark the work `interrupted`. On resume confirm writers have stopped, inspect partial changes and reconcile them without discarding unrelated work. Unstarted work can be `retired` when abandoned. Retired work never satisfies a dependency.
3. Review each diff and verify the combined result. When recording manually, append one entry to `changes` per accepted revision, including outside edits. For the example, add `"changes":[{"rev":"B","writes":["tests/parity","ui/labels"]}]` and mark both checked bets `"state":"verified","at":"B"`. Record actual effects including shared names. Keep `base` and prior changes intact. If impact is uncertain, record `["*"]`.
4. Replan. For `refresh`, rerun affected discovery against the new baseline, using the original specialist when authorized and available. Ask whether the problem still exists, rerun the decisive check, then revise scope, rerank or retire the bet. For `retest`, rerun the affected verification before trusting its verdict. Advance `at` only on fresh evidence. In the example reassess simplify at B, run it alone, and after a broad rewrite retest earlier guarantees before reconsidering speed.
5. Recompute after any change in evidence, priorities, available writers or scope. A `waiting` bet may have a blocked prerequisite. An empty wave can mean work remains. Stop on completion, user stop, exhausted budget or no promising authorized experiment. Report blocked work, stale evidence and remaining risks. Check the final integrated user workflow against the original baseline.
