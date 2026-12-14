---
name: delulu-ux
description: Run an unreasonable, behavior-preserving UX/UI interaction-craft spell on a disposable branch — make actions feel instantaneous with airtight rollback, make inputs physically forgiving and tactile, strip dead noise and unblock the primary workspace with crystal-clear information scent (without hiding frequent 1-click actions), or fuzz the live UI in a real browser until every glitch breaks. Keeps product scope intact; no unasked new features or product pivots.
---

# Delulu UX

**Make existing interactions feel impossibly crisp. Prove every claim in a real browser.**

Interaction craft is behavior-preserving; product pivots are not. On a disposable Git branch, pushing responsiveness, tactile feel, visual clarity, and chaos resilience to their ceiling — then verifying every claim with real browser artifacts — beats debating taste in the abstract.

## Non-negotiable rules

1. **No upfront ROI or "good enough" veto.** By invoking `delulu-ux`, the user already chose the target. Never write a memo arguing that the current UX is "already reasonable." Push in code until you hit a genuine physical, perceptual, or browser wall.
2. **Interaction craft only — zero product pivots, zero deleted capabilities.** Never invent new product modes, workflows, or unasked features, and never manufacture "clarity" by removing existing capabilities. Elevate *how existing flows feel, read, respond, and recover* (state/cooldown/sync/recovery feedback for existing actions is craft; new product capabilities are not).
3. **One spell, one disposable branch, cherry-pickable commits.** Before editing, create a clean branch (`delulu-ux/<spell>`) from the current revision so discarding is `git branch -D`. Never push, merge, deploy, spend money, or touch unrelated dirty work unless asked. Keep temporary screenshots and raw logs outside the git working tree (e.g., `/tmp`), and commit `src/` fixes separately from any new browser harness scripts (prefer extending an existing repo harness over writing a duplicate one). Multiple spells (only when explicitly asked) run in independent worktree branches — no scheduler or auto-merger.
4. **Never trade speed or accessibility for decoration.** Honor `prefers-reduced-motion` strictly; never add unskippable animation lag that slows down repeat/expert users; preserve keyboard-only operation, focus return, and semantic landmarks.
5. **Real browser verification — never judge feel from diffs or enthusiasm.** Verify in a real local headless browser (Chrome CDP / Playwright / Puppeteer against a local dev or built server; invoke local binaries directly or kill process groups so no server or browser orphans survive). Prefer existing project tools over adding dependencies. **Visually inspect captured screenshots** to catch overlay collisions, clipping, and duplicate banners that DOM assertions miss. Reject **vacuously true** checks — assert real DOM/computed-style/pixel/timing state, require `faultHits > 0` for every injected network/worker/storage fault, and prove new regression/fuzz checks fail on pre-fix code at the assertion level. Explicitly list unverified platforms (e.g., physical touch, iOS Safari, screen readers).

## Choose a spell

Default is **one spell**. Match the user's prompt below; if ambiguous, ask which spell to run.

### `instant` — Make every user action feel instantaneous (`<16 ms` DOM feedback) with airtight rollback
- Apply **`perceived latency`**, **`optimistic UI`**, and **`graceful degradation`**: immediate visual/affordance feedback (`<16 ms` input-to-DOM mutation, paint within `<=33 ms` / 1–2 frames), zero layout shift, stale-while-revalidate or progressive rendering, interruptible in-flight work, and deterministic rollback with one clear, non-redundant recovery path when the backend/worker rejects, times out, or goes offline.
- **Anti-cheating:** Never hide real failures, fake persistence, or silently drop failed user edits. Verify under real throttled, failing (500/timeout), and offline fault injection in a headless browser with live fault-hit counters. Keep `src/` additions proportional.
- **Artifact:** Reproducible browser timing & fault script + before/after table (input-to-DOM ms, paint/settle ms, CLS, throttled/offline behavior, rollback proof) + visually inspected screenshots of optimistic and error-recovery states.

### `tactile` — Make every input feel physically forgiving, crisp, and unmistakable
- Apply **`coyote time`** (input/edge/hover-intent grace windows), **input buffering** (capture taps slightly before cooldowns/transitions finish), **`hitstop` & `impact frame`** (for games, canvases, and high-stakes completions), drag/click deadbands and hysteresis, interruptible transitions/cameras, clear micro-confirmation, and focus/keyboard/touch parity.
- **Anti-cheating:** Never add animation delay that slows expert repeat actions. Honor `prefers-reduced-motion` strictly (remove shake/bobbing/heavy motion while preserving unmistakable state feedback). Gate headless software-WebGL timing checks on `rAF`/sim-clock deltas rather than brittle sleeps, and keep `src/` additions surgical and co-located.
- **Artifact:** Feel-mechanic ledger (mechanic, exact tuning constants, file/line, reduced-motion behavior) + rapid-input, mid-animation cancel, edge-jitter, and reduced-motion verification receipts (unit + real browser where applicable).

### `clarity` — Zero dead noise, unobstructed primary workspace, and unmistakable information scent
- Unblock the primary canvas/board/content first (eliminate blocking scrims, overlapping toolbars, and startup forms that push the workspace off-screen), strip genuine noise/duplication (repeated alerts, dangling placeholders, competing primary CTAs, premature inputs), and apply **`information scent`** (every label, unit, and icon tells a newcomer what it does *before* clicking).
- Apply **`progressive disclosure`** strictly to secondary/advanced complexity — or on narrow viewports where collapsing setup actually brings the primary workspace on-screen.
- **Anti-cheating (no Goodhart's Law minimalism):** **Never hide high-frequency 1-click primary actions (mode tabs, navigation, core presets/selectors) into dropdowns when space is already free — trading direct manipulation for empty whitespace is a regression, not clarity.** Zero deleted capabilities, zero invented features, `0` horizontal overflow (closed and open drawers/popovers), and disciplined diffs.
- **Artifact:** Visually inspected before/after desktop (`1360×900`) & mobile (`390×844`) screenshots + workspace-vs-clicks trade-off table (justifying every moved control by the primary space or noise removal it bought, proving frequent actions stayed 1-click) + capability-reachability checklist (`100%` preserved) + `0` overflow / `0` console error proof.

### `ui-fuzz` — Attack the live UI like a chaotic user until every glitch state breaks or passes
- Build a Bombadil-style **property-based UI fuzzer** running in a real headless browser: seeded sequences of rapid double-clicks, mid-flight route/tab/mode switches, offline/500/worker faults mid-submit, `320px` narrow & wide resizes mid-interaction, keyboard-only `Tab`/`Enter`/`Escape`, and `localStorage` quota/denial.
- Assert **UI liveness & hygiene invariants** on every settled step: `0` uncaught console/page errors, `0` stuck spinners/permanently disabled buttons/deadlocked modals, `0` horizontal overflow, `0` trapped focus, and clean state recovery after chaos.
- **Anti-cheating:** Verify `faultHits > 0` for every injected fault class (watch out for interception APIs that silently miss Web Worker fetches), shrink every discovered UI bug to a minimal deterministic browser reproducer, prove it fails on `main` at the assertion level, fix the root cause in separate commits from the harness, and keep default test suites fast.
- **Artifact:** Chaos ledger (seeded actions run, viewports/faults covered with hit counts, bugs discovered with minimal browser reproducers, final `0` errors / `0` stuck states / `0` overflow receipt).

### `custom` — Ad hoc absurd UX/UI craft constraint
- Run any user-supplied unreasonable UX/UI craft goal (e.g., *"100% usable keyboard-only in under 10 keystrokes"*, *"zero layout shift from 320px to 2560px"*) under the exact same rules: no upfront veto, isolated branch, real browser artifacts.

## Handoff format

Lead with the **bottom-line receipt** (e.g., `input-to-feedback 240 ms → 8 ms + 3/3 fault rollbacks proven`, `blocking scrim removed + 0 noise collisions while keeping all primary actions 1-click`, `5 live UI chaos bugs found & fixed across 400 browser actions`), then:
1. Branch name and commit list.
2. **Verification artifacts** (tables, timings, screenshot paths, capability checklist, or shrunk browser reproducers).
3. **Where the real wall was** — what remained irreducible after pushing in code.
4. **Honest caveats / risks** (including unverified devices/browsers/accessibility tools) so the user can merge, cherry-pick, or `git branch -D` in two minutes.
