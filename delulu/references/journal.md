# Local campaign journal

Use [journal.py](../scripts/journal.py) for a multi-wave implementation in one Git checkout. It saves the plan, owners, local revisions, evidence and next decisions in SQLite. One coordinator owns the database. Store it and all input files outside the checkout in a private directory. Commands, local paths and notes are recorded verbatim. Omit secrets and private data.

Use Python 3.9+ with SQLite and Git. The journal hashes the working tree and index on each live check. Check project size first. For large repositories, submodules, unresolved merges or multiple checkouts, use [the standalone planner](scheduling.md) with separate manual audits or journals per root. Never infer that matching relative paths make two checkouts identical.

## Start and claim

Use an existing local project root and a fresh pending plan, like the scheduling guide example. Keep the original commit and workload in the plan. Run from the skill directory.

```sh
python3 -B scripts/journal.py "$DB" init "$PLAN" --root "$PROJECT"
python3 -B scripts/journal.py "$DB" claim "$OWNERS" --root "$PROJECT" --minutes 20
python3 -B scripts/journal.py "$DB" status --root "$PROJECT"
```

The owners file maps each ID in exactly one offered wave to a distinct writer, for example `{"guards":"ana","labels":"lee"}`. Choose the default wave or the alternative after weighing delay and risk. Never combine them. For solo work, set slots to one. Confirm the lease before handing out writes. Its default lifetime is 30 minutes. Expiry requires reconciliation. It never silently grants another writer permission.

## Verify the actual result

Stop all writers before verifying. Run status. Investigate every path in `audit.outside` and check the files in each owner's `audit.by_scope`. The audit compares final paths to scopes. It cannot attribute individual actions, detect transient changes or enforce a filesystem lock. It includes staged changes, tracked files, nonignored untracked files and ignored files under explicit writes or outputs. List generated directories explicitly even for an exclusive rewrite. Unlisted ignored files, writes outside the root and undeclared semantic effects require manual review.

Record `audit.fingerprint` before testing. Run the actual tests separately and check the fingerprint again. If the tested tree changed, repeat on stable inputs. Use `accept` with evidence for every owner. Example for a one-writer wave, replacing the sample values with actual evidence.

```json
{
  "guards": {
    "fingerprint":"the SHA-256 from status",
    "passed":true,
    "command":"python3 -m unittest tests.test_parity",
    "result":"All 36 traces matched",
    "measurements":{"traces":36,"mismatches":0},
    "reason":"The same workload preserved every recorded transition."
  }
}
```

Use `qualitative` with a justification in place of measurements for a qualitative check. Add an exact `counterexample` command where available. The journal checks structure and revision identity. The coordinator must judge the evidence. It never runs recorded commands.

```sh
python3 -B scripts/journal.py "$DB" accept "$EVIDENCE" --root "$PROJECT"
python3 -B scripts/journal.py "$DB" recheck "$FRESH" --root "$PROJECT"
```

Only recheck IDs currently in `next.refresh` or `next.retest`. Use the same evidence format on the current fingerprint. Recheck a pending idea to confirm it still makes sense. A rejected idea can be retired. Replan after each acceptance. Use `next.why` to follow a dependency to the changed input.

## Other actions

Use the same database, root and optional JSON input convention.

- `note` records an observation without changing any verdict. Include `observation`, the exact command, baseline, failed prediction or missing evidence.
- `revise` accepts `{"bet":{...},"reason":"..."}` for a pending proposal. Supply its full replacement without advancing the tested revision. `reorder` takes an array of all IDs in priority order. Both require an idle, reconciled workspace.
- `reconcile` after interruption, scope overrun or expiry requires `{"stopped":true,"reason":"..."}`. Confirm that the writers stopped and inspect the diff first. Optionally include `"retire":["id"]`. Surviving partial changes invalidate all old evidence. This command never restores files. Keep unrelated user edits.
- `history` returns the local event trail. `snapshot` exports the last saved plan. Use live `status` before resuming because exported records cannot detect subsequent drift.
