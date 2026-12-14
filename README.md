# Delulu

A tiny, zero-script spellbook for running unreasonable, behavior-preserving engineering spells on a disposable Git branch — and verifying the results ruthlessly.

**Swing for the impossible in code. Be mercilessly honest in verification.**

## The spells

| Spell | Goal |
| --- | --- |
| `halve` | Delete half the codebase without breaking anything (no golfing, no dep smuggling). |
| `100x` | Make the real end-to-end workload 100× faster at equal output. |
| `bug-props` | Mine `git log` and turn every past bug family into a non-vacuous property test. |
| `invariants` | Find unwritten laws (liveness, deadlock freedom, linearizability, math/data) — prove or break them. |
| `states` | Expose every implicit state machine into explicit tagged states elevating UX, DX, and AX. |
| `garden` | Replace unstructured agent prose, excuse comments, and recurring traps with types, lints, and tests. |
| `custom` | Run any ad hoc absurd engineering constraint under the same contract. |

## Usage

Invoke one spell at a time on a disposable branch:

```text
$delulu halve
$delulu 100x
$delulu states
$delulu garden
$delulu custom: zero runtime dependencies
```

Or explicitly ask to run several spells in **independent isolated worktree branches** (`delulu/halve`, `delulu/invariants`, etc.) — no wave scheduler, no ranking committee, no auto-merge. Review each branch's verification artifacts and merge, cherry-pick, or `git branch -D`.

## Source & install

The entire skill lives in [delulu/SKILL.md](delulu/SKILL.md). To install or update it for Codex:

```sh
rm -rf ~/.codex/skills/delulu && cp -R delulu ~/.codex/skills/delulu
```
