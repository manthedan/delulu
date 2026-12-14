# One specialist per dimension

Use when the user requests agents by dimension. Follow the shared [campaign](campaign.md) for scope, ranking and verification. Keep discovery independent so agents can disagree.

## Prepare a wave

Set a shared goal, baseline, map of entry points, constraints and total budget. Divide that budget across the requested agents and reserve room for verification. Include an explicit per-agent limit. Omit your favored solution and earlier agents' conclusions. Give project-wide specialists the full map.

Use [briefs.py](../scripts/briefs.py) from the skill directory to pair each opening challenge with its test. It prints assignments locally. It cannot start agents. For example, assuming the user authorized two specialists on a local checkout, replace the project details with the actual task.

```sh
python3 scripts/briefs.py Performance Verification --context 'Inspect the chess app in the current directory at HEAD. Preserve depth 16 and the exact annotated game. Trace review and reload from src/lc0/analysisBrowser.ts. Read local source and existing measurements only. Spend at most two minutes each.'
```

Use `original` for the first 12 or `all` for 20 when capacity permits. For small waves pass only the names in that wave. If Python is unavailable, assemble the same assignments from the table and the script's message template. Adapt to the requested project while keeping the ambition, decisive check and restrictions intact. If mandatory guidance is missing, supply it before dispatch.

## Dispatch and account for each assignment

- Before dispatch, check the names against the requested set. Give each specialist exactly one complete challenge and its test. Use the available delegation tools, with independent context where supported. Include the actual project path if the agent starts elsewhere.
- Launch one distinct subagent per requested dimension. Respect ordered work and concurrency limits. Queue remaining names as slots open. Track name, agent, status and returned evidence. Treat an unavailable slot, cancellation or missing result as incomplete. Report any permitted solo fallback separately. Honor a stop or reduction immediately.
- Keep the first round read-only. As coordinator, reconcile the results using the campaign guide. Use [the scheduler](scheduling.md) for implementation waves. Only delegate edits when authorized. Rerun affected specialists on the new baseline after structural changes, including requests to falsify their original proposals. Preserve the reviewer's independence where authorized.

## Rebut the strongest proposals

After the blind round, share the ranked finalists and relevant evidence. Have the most relevant opposing specialist attack the leading assumption. Use existing agents where authorized. Otherwise run the check yourself and label it accordingly. Limit the round to decision-changing disagreements. Here is one example.

```sh
python3 scripts/briefs.py Reliability --context 'Inspect local source only for two minutes. Preserve the existing memory budget and retry behavior.' --rebut 'Reuse the prepared city on rematch. A first-frame benchmark improved, but renderer recovery has only been tested once.'
```

Let the original proponent answer with a counterexample, correction or discriminating test. Rerank using the result. Record unresolved objections as risks. Convergence between agents can prioritize an experiment. It cannot substitute for user evidence.
