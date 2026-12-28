# Batch delivery · preparation, handoff and reconciliation

**Scope.** An operational design guide for preparing files or records in groups for a downstream consumer. Derived from recurring workflow reviews, 27 December 2026. Proposed engineering practice, not certification for a particular service. Reassess if the recipient, identity policy, retention agreement or delivery mechanism changes. The owner of the receiving process settles conflicting identity rules.

## The job

A coordinator wants the next batch without resending an earlier one. Local preparation, transfer to a human, import and downstream contact are separate milestones. A request to inspect a batch does not authorize moving the queue. A content-generation job with no receiving ledger can use a simpler [handoff check](../patterns/effects.md).

| Decision | Evidence to consult | Boundary |
|---|---|---|
| Is an item eligible? | Observed source identity, exclusions and current policy | Keep ambiguous matches separate from accepted items. |
| Can we include it again? | Stable delivery key and the receiver’s previous acceptances | Entity identity and permission to contact can differ. |
| Can we rebuild? | Complete input manifest, dependencies and last working delivery | Prepare a replacement before withdrawing eligible old work. Freeze acknowledged handoffs. |
| Did it arrive? | Receipt tied to the batch, destination and revision | Local file, copy, import and successful outcome require separate evidence. |

## Worked fixture

A fictional museum has approved items A, B and C. B was handed off last week and is protected. A replacement run must prepare A and C. A candidate containing A twice has the right count and wrong membership. A successful preview of A and C leaves both unshipped. A later import returns a receipt for A and times out on C. A new session should report B as previously handed off, A as acknowledged for this import, and C as unresolved. No additional send follows from a status request.

Test the same case with the final source absent and the previous delivery still in use. A successful refusal preserves the original files, the receiving ledger and the ability to resume. Then restore the source and confirm a held preview remains held, including the final summary. Move disputed identity or scope changes to a human. A narrow executor can return a state and item IDs without authority to deliver or amend eligibility.

## Limits

A destination with no queryable receipt may require a manual confirmation. Never assume either safe replay or permanent loss. If this guide is unavailable, use the shared [run pattern](../patterns/runs.md), identify the receiving authority and ask for the missing contract.
