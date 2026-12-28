# Reliability engineering

Reliability starts with what the system must preserve under failure. “Never lose a source” and “never send twice” require different evidence. Do not promise exactly-once delivery from a local flag.

| Observation | Next step |
|---|---|
| A missing input was never acquired | Mark unavailable. Retry within the remaining grant only for a transient failure. |
| A source returned no items after an error | Keep failure distinct from a legitimate empty result. |
| A local generation stopped halfway | Quarantine the partial output. Restart from the last verified input or restore the last good artifact. |
| A remote request timed out after submission | Look up the operation ID at the destination before any retry. No proof means hold. |
| The source changed during processing | Reconcile revisions. Invalidate only affected results when dependency identity is known. |
| A quota or disk ceiling is near | Preserve a checkpoint and stop before irreversible or unrecoverable work. |

An idempotent operation has the same intended effect when repeated with the same key and input. A file named after a customer is rarely a sufficient key. Include the intended period or revision. Reject a reused key with different content. Store failures and exceptions alongside accepted results. One failed record need not block unaffected work unless the contract requires an atomic batch.

## Fallbacks

Specify what useful work remains when a tool, account, model or network is unavailable. A local summary based on yesterday’s data may be appropriate if plainly dated. An external approval, live inventory count or verified identity cannot be replaced by a guess. A model switch must preserve access limits and confidentiality.

Verify recovery with a disposable interrupt at the commit boundary. Check that complete items remain unchanged, uncertain items are held and a retry makes progress only on incomplete items. See [run records](../patterns/runs.md).

## Protect adjacent stores

A correct operation on one store can leave another stale or unavailable. Before replacing the current output, inventory external effects and reconcile the revision at each handoff. The [effect verification pattern](../patterns/effects.md) covers late failures, stale receipts and resource ownership.
