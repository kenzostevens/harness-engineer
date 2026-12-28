# Optimize an existing capability

Use for a repeated expensive or unreliable task. For unexplained failure, [audit](audit.md) first. Do not optimize an operation whose actual outcome cannot yet be observed.

1. Choose a repeated job. Identify the governing quality standard, protected constraints, real resource limit and an independent failure check. Preserve the original. Use [performance accounting](../engineering/performance.md) to decide whether the expected savings cover the work.
2. Record a baseline run when authorized or inspect an existing trace. Include model, effort, app, inputs, output, setup cost, time, attempts, actions and human corrections where known. Mark unobserved fields unknown.
3. Find one cost driver. Can a tool replace repeated rewriting, a smaller route avoid unnecessary reads, or a stable intermediate avoid rerunning the whole job? Check invalidation and eligibility first. Work on a copy.
4. Compare like with like. Blind names for subjective output. Include an adversarial example and a fresh case. One small speed gain cannot override missing facts or a boundary violation. Use [the comparison record](../templates/comparison.md).
5. On loss, retain the working original, isolate the reason and propose the next change. On a tie prefer the simpler implementation if migration cost is justified. End when the agreed limit is reached, new evidence stops arriving or the remaining choice requires the owner.

Report results and confidence. Do not rewrite the grader, deploy a winner or expand the budget without the relevant authorization.
