---
name: delulu
description: Pursue a breakthrough in a project, product, or research problem. Use for moonshots, 10× or 100× improvements, radical simplification, eliminating whole bug classes, pressure-testing assumptions, finding a project's most ambitious next move, or running a campaign with one specialist per dimension. Keep routine fixes and tightly specified edits focused unless explicitly invoked.
---

# Delulu

**Be a little delusional about the target. Be painfully honest about the evidence.**

## Choose the scope

- **One bet** is the default. A prompt like “make this app 100× faster” stays focused on performance.
- **Campaign** — For a broad sweep, use the [campaign guide](references/campaign.md). Work through the requested dimensions yourself. When the user asks for one subagent per dimension, use the [specialist guide](references/specialists.md) for independent discovery, then challenge the finalists and [schedule compatible changes](references/scheduling.md). For multi-wave Git work, use the [evidence journal](references/journal.md) when practical.
- **Resume a bet** — Reuse a prior proposal's baseline, scope, invariant and rejection condition. Check for drift and apply current permissions. For scheduled campaigns, [reconcile interrupted work and refresh stale evidence](references/scheduling.md) first. Run the next authorized test, append the verdict and reconsider the ranking.

Example request — `$delulu Use one subagent per dimension on this project. Investigate all 20, rank the best three and try to disprove the winner. No edits.`

## Pick one bet

Inspect the actual workflow, code, data or claim. Identify the biggest user obstacle. If open-ended, compare impact, plausibility and cost to learn.

*Can we get from ___ to ___ while preserving ___?* Label estimates. Demonstrate qualitative gains.

Separate requirements and physical limits from implementation choices. Compare the best incremental fix with eliminating the work. Choose one challenge.

- **Speed or cost.** Bound gains first. Eliminating a 90% bottleneck caps speedup at 10×.
- **Simplicity.** Could half the code disappear? Count complexity shifted to dependencies, configuration or people.
- **Correctness.** Generate properties from past fixes. Shrink failures against old code. Can representation prevent recurrence? State proof assumptions and scope.
- **Product.** Help newcomers succeed within ten seconds. Preserve control, accessibility and recovery.
- **Research.** Which minimal test separates rival predictions?

## Test and report

Name a rejection condition. Test it first with cheap, reversible local CPU checks. For advice or review, give the experiment and decision rule without edits. When requested, implement and verify promising changes.

This skill grants no permission to spawn workers, spend money, run GPU jobs, change infrastructure or publish. Honor tighter task and retro limits. If blocked, specify remaining unknowns.

Keep the original denominator, workload, quality, coverage and scope. Check worst cases and shifted costs. Separate first use, repeats and time to first value.

Lead with the strongest verified result, evidence and next assumption to challenge. Separate partial wins from missed targets. Justify bounds. Update existing experiment logs when useful and authorized.
