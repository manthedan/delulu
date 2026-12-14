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

## Sister skill: `delulu-ux`

Behavior-preserving UX/UI interaction craft verified in a real browser ([delulu-ux/SKILL.md](delulu-ux/SKILL.md)):

| Spell | Goal |
| --- | --- |
| `instant` | Make actions feel `<16 ms` instantaneous (`perceived latency`, `optimistic UI`, `graceful degradation`) with airtight rollback. |
| `tactile` | Make inputs physically forgiving and crisp (`coyote time`, input buffering, `hitstop`/`impact frame`, reduced-motion). |
| `clarity` | Unblock the primary workspace and strip dead noise (`progressive disclosure`, `information scent`) without hiding 1-click primary actions. |
| `ui-fuzz` | Bombadil-style chaos fuzzer in a real browser until every glitch, overflow, or deadlocked state breaks or passes. |
| `custom` | Run any ad hoc absurd UX/UI craft constraint under the same contract. |

```text
$delulu-ux instant
$delulu-ux tactile
$delulu-ux clarity
$delulu-ux ui-fuzz
```

Or explicitly ask to run several spells in **independent isolated worktree branches** (`delulu/halve`, `delulu-ux/clarity`, etc.) — no wave scheduler, no ranking committee, no auto-merge. Review each branch's verification artifacts and merge, cherry-pick, or `git branch -D`.

## Source & install

The repo houses two tiny, zero-script sister skills:

- **[delulu/SKILL.md](delulu/SKILL.md)** — universal behavior-preserving code craft (`halve`, `100x`, `bug-props`, `invariants`, `states`, `garden`, `custom`).
- **[delulu-ux/SKILL.md](delulu-ux/SKILL.md)** — behavior-preserving UX/UI interaction craft with real browser verification (`instant`, `tactile`, `clarity`, `ui-fuzz`, `custom`).

To install or update both for Codex and Claude Code (symlinking keeps edits live):

```sh
for dir in ~/.codex/skills ~/.claude/skills; do
  mkdir -p "$dir"
  ln -sfn "$PWD/delulu" "$dir/delulu"
  ln -sfn "$PWD/delulu-ux" "$dir/delulu-ux"
done
```
