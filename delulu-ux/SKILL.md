---
name: delulu-ux
description: Use on any web app/UI for unreasonable, behavior-preserving UX/UI prompts on a disposable branch, verified in a real browser (instant feedback with rollback, tactile input feel, workspace clarity without hiding frequent actions, or live browser UI fuzzing). Not for new features or routine UI tweaks.
---

# delulu-ux

Delusional prompting for UI/UX craft. Push responsiveness, feel, clarity, and resilience on a disposable branch; verify every claim in a real browser.

## Rules

1. **Don't talk yourself out of it.** The user already chose the target. Don't argue the UX is "already fine." Push in code until you hit a real physical, perceptual, or browser wall.
2. **Interaction craft only — no feature creep, no deleted capabilities.** Don't invent new modes or workflows, and don't fake "clarity" by removing features. Improve how existing flows feel, read, respond, and recover (state/cooldown/sync/recovery feedback for existing actions is craft; new product capabilities are not).
3. **One prompt, one branch (`delulu-ux/<name>`), clean commits.** Branch from `HEAD` before editing so discarding is `git branch -D`. Never push, merge, deploy, spend money, or touch unrelated dirty files unless asked. Keep temp screenshots/logs outside the repo (e.g., `/tmp`), and commit `src/` fixes separately from browser test scripts (extend an existing harness before writing a new one). If explicitly asked to run multiple prompts, put each in its own worktree branch.
4. **Don't trade speed or accessibility for polish.** Strictly honor `prefers-reduced-motion`; never add unskippable animation delay for repeat/expert users; keep keyboard navigation, focus return, and semantic landmarks intact.
5. **Verify in a real browser.** Run local headless Chrome CDP / Playwright / Puppeteer against a local server (invoke binaries directly or kill process groups so nothing lingers). Prefer existing tools over new deps. **Visually inspect captured screenshots** to catch overlaps, clipping, and duplicate alerts that DOM checks miss. Assert real DOM/style/pixel/timing state, require `faultHits > 0` for injected network/worker/storage faults, and prove new checks fail on pre-fix code at the assertion level. List untested surfaces (physical touch, iOS Safari, screen readers).

## Prompts

Default is one prompt. Match the user's request below; if unclear, ask which one to run.

### `instant` — Make actions feel `<16 ms` with real rollback
- Apply perceived-latency techniques, optimistic UI, and graceful degradation: `<16 ms` input-to-DOM mutation, paint within `<=33 ms` (1–2 frames), zero layout shift, stale-while-revalidate or progressive rendering, cancelable in-flight work, and clean rollback with a single non-redundant recovery notice on reject, timeout, or offline.
- **No cheating:** Don't hide failures, fake persistence, or silently drop failed edits. Verify under real throttled, 500/timeout, and offline fault injection with live fault-hit counters. Keep `src/` additions proportional.
- **Receipt:** Reproducible browser timing/fault script + before/after table (input-to-DOM ms, paint/settle ms, CLS, throttled/offline rollback proof) + inspected screenshots of optimistic and error-recovery states.

### `tactile` — Make inputs forgiving and crisp
- Apply coyote time (input/edge/hover-intent grace windows), input buffering before cooldowns/transitions finish, hitstop/impact frames (for games, canvases, high-stakes actions), drag/click deadbands and hysteresis, interruptible transitions/cameras, clear micro-confirmation, and focus/keyboard/touch parity.
- **No cheating:** Never add animation lag that slows expert repeat actions. Strictly honor `prefers-reduced-motion` (drop shake/bobbing/heavy motion while keeping clear state feedback). Gate headless software-WebGL timing on `rAF`/sim-clock deltas, not brittle sleeps. Keep `src/` edits surgical.
- **Receipt:** Mechanics table (mechanic, tuning constants, file/line, reduced-motion behavior) + rapid-input, mid-animation cancel, edge-jitter, and reduced-motion checks (unit + browser where relevant).

### `clarity` — Unblock the main workspace and cut noise
- Unblock the primary canvas/board/content first (remove blocking scrims, overlapping toolbars, startup forms pushing the workspace off-screen), strip genuine noise/duplication (repeated alerts, dangling placeholders, competing CTAs, premature inputs), and make labels, units, and icons self-explanatory before clicking.
- Use progressive disclosure only for secondary/advanced controls — or on narrow viewports where collapsing setup brings the primary workspace on-screen.
- **No cheating (no Goodhart minimalism):** Never hide high-frequency 1-click primary actions (mode tabs, nav, core presets/selectors) in dropdowns when space is already free — trading direct manipulation for empty space is a regression. Keep `100%` of capabilities, invent `0` features, `0` horizontal overflow (closed and open drawers/popovers), disciplined diffs.
- **Receipt:** Inspected before/after desktop (`1360x900`) & mobile (`390x844`) screenshots + workspace-vs-clicks table (justifying every moved control and proving frequent actions stayed 1-click) + capability checklist + `0` overflow / `0` console errors.

### `ui-fuzz` — Fuzz the live UI in a real browser
- Build a Bombadil-style seeded browser fuzzer: rapid double-clicks, mid-flight route/tab/mode switches, offline/500/worker faults mid-submit, `320px` narrow & wide resizes mid-action, keyboard-only `Tab`/`Enter`/`Escape`, and `localStorage` quota/denial.
- Assert on every settled step: `0` console/page errors, `0` stuck spinners / permanently disabled buttons / deadlocked modals, `0` horizontal overflow, `0` trapped focus, clean state recovery.
- **No cheating:** Verify `faultHits > 0` for every fault class (watch out for interception APIs that silently miss Web Worker fetches), shrink each bug to a minimal deterministic reproducer that fails on `main` at the assertion level, commit fixes separately from the harness, and keep default test suites fast.
- **Receipt:** Fuzz summary (actions run, viewports/faults with hit counts, bugs + minimal repros, final `0` errors / `0` stuck states / `0` overflow).

### `custom` — Ad hoc unreasonable UX/UI craft constraint
- Run any user-supplied UX/UI constraint (e.g., *"100% keyboard-only in under 10 keystrokes"*, *"zero layout shift from 320px to 2560px"*) under the same rules: no upfront veto, isolated branch, real browser receipts.

## Output

Lead with the bottom-line result (e.g., `input-to-feedback 240 ms -> 8 ms + 3/3 fault rollbacks`, `5 UI chaos bugs fixed across 400 browser actions`), then:
1. Branch name and commit list.
2. Verification receipts (tables, timings, screenshot paths, capability checklist, or repros).
3. Where the real wall was.
4. Caveats or risks (untested devices/browsers/a11y tools) so the user can merge, cherry-pick, or `git branch -D`.
