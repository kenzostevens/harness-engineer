# Upgrade a working harness

Keep the project’s working knowledge and change the smallest mechanism that explains the observed failure.

* Start with [audit](audit.md). Identify a baseline artifact, one protected behavior, a real failure mode and what would make the change unacceptable. Check local rules before changing a file.
* Separate stable business rules, dated facts, approval boundaries, checkable invariants and model-specific coaching. Remove an old workaround only with a reason. Keep the original recoverable. A new model alone is insufficient justification.
* Choose one change family at a time. For example, point a stale reading list to a current source. Update the affected entry, dependent checks and pointers together. For relocations use [migration](migrate.md).
* Run the narrowest decisive check and a relevant regression. If the comparison is inconclusive, retain the working version unless the owner separately approves a change on other evidence. Preserve the open question. Document the difference, rollback and any unresolved outside dependency.

## Upgrading a portfolio of projects

Create a per-workspace map first. Respect independent repositories, private and archived boundaries, ongoing sessions, nested engines and the different users they serve. Classify each as keep, repair, deeper study or blocked with a reason. Do not use a blanket replacement. A direction to improve workspaces does not automatically authorize altering business terms, reactivating jobs, changing repositories, using accounts or running services.

Group work by risk and isolate one workspace at a time. Start with a reversible change whose benefit is measurable. Continue within the authorized scope. A regression or an unowned decision pauses that part. Preserve an outcome and rollback record per target. No cross-repository commit. Do not maintain a permanent central status ledger that every project must update.

## Measure what changed

Start a multi-project assessment through [portfolio](portfolio.md). After an authorized repair, replay an approved representative case and an unaffected one. For ongoing use, observe normal corrections and failures when the evidence is already available and permitted. Record how often the task actually occurred. No complaints is not evidence of success when there were no opportunities. Revert or propose a narrower change if the boundary fails. Add lessons through [contribution review](contribute.md).
