# Delulu v5 field checks

The Katamari v4 checkout and captured campaign logs supplied the cases. No game code, playtest or running services were changed. This was a read-only replay alongside local tests of the new tools. A fresh 20-specialist v5 campaign and human validation are still pending.

## What we reproduced

- Both Vite path spellings refer to one file. The legacy string-only mode let both writers through. With the actual project root, the v5 planner holds the second writer and names the shared target.
- The saved final snapshot retains its 12 verified entries. This checks planner compatibility only. It does not independently validate the game's claims.
- Reconstructing the fourth wave identified the stale seats and delivery checks. The planner explains how the change in scripts/home/service.ts affected seats, then simulation, then races.
- The logs saved decisions and a final plan. Intermediate inputs were reconstructed from the documented scopes and revision history. With reset ranked first and a broad simulation prerequisite the planner suggested races and art together as an alternative. In a separate scenario where the renderer was needed only for final verification, reset could share their wave. Both scenarios test scheduling logic. Neither measures speed or proves the scope split was appropriate for the original project.

## Reproduce

Use Python 3.9 or newer with Git and SQLite. The first four commands work without the game or a network. The final one reads the original Katamari checkout with its installed Vite alias and ignored December 12 campaign logs. The archive excludes those project files.

```sh
python3 -B test_scheduler.py
python3 -B test_v5.py
python3 -B smoke.py
python3 -B regression.py
python3 -B field.py /path/to/katamari
```

The original suite enumerates 12,288 bounded cases. Additional checks exercise resource aliases, implementation versus verification scopes, generated outputs, alternate waves, dependency paths, workspace drift, expired claims and promotion of evidence. The CLI smoke test runs a small real two-edit wave in a disposable Git checkout. The compatibility checks replay the v4 pilot, including the 0x88 file-ownership example, and compare all 20 original discovery assignments.

## Limits

Declared scopes still need human or agent judgment. A journal cannot prove which writer changed a file, detect every external write or establish that a reported command ran. Keep the database private. Repeated hashing has a cost on large checkouts. Use the standalone planner with manual audit when the project is too large for per-check hashing.
