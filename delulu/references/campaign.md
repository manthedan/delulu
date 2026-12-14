# Multi-pass campaigns

Map the project before picking a target. Trace a real user's goal across features, including what happens before they open the app and after they leave. For a project-wide request, give each dimension access to the whole map. Check for neglected areas before concluding that every important problem lives in the same feature.

Honor the user's selection and order. The original twelve run from Performance through Accessibility. A full campaign includes the eight additional dimensions below. A named subset takes precedence. A negative result can retire a bad idea.

Preserve the original baseline. Compare a direct fix, removing the work, and a different route to the goal. Pick one bet per dimension. Use the opening challenge verbatim where it fits, then make it concrete for this project. Keep the ambition when adapting it. Name the observation that would make you abandon it.

| Dimension | Opening challenge | How to put it at risk |
| --- | --- | --- |
| Performance | Make this app 100× faster. Calculate the lower bound first. What work has to vanish? | Time the whole user action at equal quality. Separate first use, repeats and varied inputs. |
| Simplicity | Delete half the implementation while preserving every observable behavior. Which concept can disappear? | Fix the boundary first. Count helpers, dependencies and configuration. Compare success, error and cancellation traces. |
| Correctness | Turn every bug we've ever fixed into a property test that catches its entire family. | Count historical fixes, unclassified cases and generalized families. Show a minimal failure on the old code. |
| Verification | Find the unwritten laws of this system. Prove them or break them with the shortest possible sequence. | State assumptions, explore transitions and replay a counterexample in the real implementation. Distinguish bounded checks from proof. |
| Architecture | Start over today with everything we now know. Which entire layer would you refuse to rebuild? | Trace a real caller through the proposed design. Account for migration, compatibility and the old path's removal. |
| UX | Eliminate 90% of the decisions between a fresh start and the first useful result. | Count choices on the same task. Check undo, recovery, consent and what a newcomer actually understands. |
| Reliability | Make a whole class of outages impossible, even if every callback arrives at the worst possible time. | Identify the state that must become impossible. Force late completions, cancellation, retries and partial writes. |
| Cost | Deliver the same result with 1% of the compute budget. Where are we paying twice? | Measure actual expensive units, misses and invalidation. Compare output independently and track new memory, storage and latency costs. |
| Research | Design the single experiment most likely to overturn our favorite conclusion. | Find rival predictions, vary a confounder and specify in advance what would change the decision. |
| Product | Give a loyal user of the incumbent a reason to switch in their first ten seconds. | Demonstrate one complete task with a real user artifact. Identify what would count as an unaided return visit. |
| Automation | Retire the recurring task that everyone assumes will always need a human. | Replay one real intervention. Inject a failure, preserve the last good state and retain decisions requiring judgment or consent. |
| Accessibility | Put our most sophisticated capability in the hands of a complete beginner on day one. | Remove jargon and sensory prerequisites. Test sequential keyboard use and ask a newcomer to explain the result when possible. |
| Discovery | Find five problems users have never put into words. Which one is costing them the most? | Trace workarounds, repeated steps or abandoned paths. Separate observed friction from hypotheses and give a competing explanation. |
| Composition | Invent a flagship feature using only capabilities we already ship. What becomes possible when two screens share the same work? | Follow one artifact across boundaries and back. Check for re-entry, lost context, surprise work and recovery after interruption. |
| Inversion | Reverse the assumption everyone treats as a law. Can the opposite design beat us at our own game? | Identify a concrete assumption and compare both designs on the same task, including the case that most favors the current one. |
| Delight | Create one moment so satisfying that someone would interrupt a friend to show them. | Describe a ten-second interaction. Check replay, reduced motion and the hundredth use. Treat enthusiasm as unverified until observed. |
| Leverage | Make the next ten improvements easier with one change today. | Replay several unrelated past changes against the idea. Count steps removed and charge the cost of maintaining the new mechanism. |
| Subtraction | Make a whole feature unnecessary. Can its users still get everything they came for? | Remove it in a reversible sketch. Walk through expert, infrequent and recovery use cases. Identify anyone left stranded. |
| Competition | Design the rival that would make this project obsolete. What would it do on day one that we can't copy overnight? | Name the underserved user, the rival's advantage and a fair head-to-head task. Challenge the advantage against our best existing workflow. |
| Compounding | Make the product more useful on its hundredth use than its first, without asking the user to maintain it. | Identify what accumulates. Compare first and repeat use, stale or harmful history, reset and deletion. Respect privacy and user control. |

## Decide what to keep

Look for proposals that reinforce or contradict one another. A fast cache and a correctness guarantee may depend on different definitions of “same.” A saved answer can spoil a blind exercise. Check those boundaries explicitly.

Rank by user impact, evidence, cost to learn and downside. Combine overlapping work without double-counting benefits. Test the uncertainty most likely to change the ranking. Give compelling product ideas a fair test even when an engineering gain is easier to measure.

After independent discovery, [give the leading proposal a rebuttal round](specialists.md) before committing to expensive work. Record what could change the ranking.

For user-facing changes reserve a later validation round. Define an unaided task, a fair comparison, a success threshold and a decision if it fails. Watch a newcomer try it when authorized. For repeat-use claims, check for a voluntary return. Keep human validation pending when unavailable. Automated scripts and specialist agreement cannot establish comprehension, delight or retention. Do not contact people or collect data without authorization.

Make each finalist resumable. Include its scope, original baseline and workload, invariant, evidence, next experiment and rejection condition together. A later session can append the verdict and rerank without repeating discovery. Carry forward evidence only within its scope. A proposal alone grants no permissions.

Match the requested outcome. For advice, rank the opportunities and give the cheapest decisive experiment. For implementation, carry the requested scope through to verified changes. For multiple changes, [schedule one wave at a time](scheduling.md). Decide exclusivity from affected resources, verify each wave and rerun affected discovery before dispatching more writers. Preserve the original denominator and compare dependent changes to their immediate parent as well. Review the combined changes for missed interactions, then retest the first useful result, failures and recovery.

Lead with what a user can now do. Separate demonstrated wins, failed targets and hypotheses that still need people or representative workloads. Include the most consequential miss and what could change your mind. When a preview is requested, give a short path to the defining moment with a sample that actually demonstrates it.
