# delulu

Delusional prompting saved as a Skill.

Run an unreasonable, behavior-preserving prompt on a disposable branch and verify the result honestly.

## `delulu`

Codebase prompts ([delulu/SKILL.md](delulu/SKILL.md)):

| Prompt | Goal |
| --- | --- |
| `halve` | Delete half the codebase without breaking anything (no golfing, no new deps). |
| `100x` | Make the real workload 100x faster with identical output. |
| `bug-props` | Turn every past bug family in `git log` into a property test. |
| `invariants` | Find implicit invariants and prove them or produce counterexamples. |
| `states` | Turn implicit state machines into explicit tagged states. |
| `garden` | Replace agent prose and recurring footguns with types, lints, and tests. |
| `custom` | Any other unreasonable engineering constraint. |

```text
$delulu halve
$delulu 100x
$delulu custom: zero runtime dependencies
```

## `delulu-ux`

UI/UX prompts verified in a real browser ([delulu-ux/SKILL.md](delulu-ux/SKILL.md)):

| Prompt | Goal |
| --- | --- |
| `instant` | Make interactions feel `<16 ms` with real rollback on failure or offline. |
| `tactile` | Add forgiving input feel (coyote time, buffering, hitstop, deadbands, reduced-motion). |
| `clarity` | Unblock the main workspace and cut noise without hiding frequent 1-click actions. |
| `ui-fuzz` | Fuzz the live UI in a browser to expose glitches, overflows, and stuck states. |
| `custom` | Any other unreasonable UX/UI craft constraint. |

```text
$delulu-ux instant
$delulu-ux clarity
$delulu-ux ui-fuzz
```

## Install

```sh
for dir in ~/.codex/skills ~/.claude/skills; do
  mkdir -p "$dir"
  ln -sfn "$PWD/delulu" "$dir/delulu"
  ln -sfn "$PWD/delulu-ux" "$dir/delulu-ux"
done
```
