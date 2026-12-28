# A data pipeline that can resume

A distributor provides permitted supplier catalogs and wants batches of 100 unique product offers. Preparation is authorized. Sending batches to partners requires a separate grant.

```text
catalog/
  AGENTS.md
  rules/eligibility.md
  runs/<id>/plan.json
  runs/<id>/receipts/
  records/products/
  exports/<batch-id>/
```

**Plan.** Freeze catalog revisions and eligibility rules. Use supplier plus SKU plus period as the offer key. A product’s title alone cannot identify it. The run record keeps the input fingerprint, authorized quantity, result status, failure reason and next legal action. Keep raw sources separate from normalized rows.

**Acquire and classify.** Of 250 observed rows, 12 duplicate another offer, eight are ambiguous, five fail eligibility and 225 qualify. These are disjoint groups. Verify 250 equals 12 + 8 + 5 + 225. A failed source is separately incomplete and cannot be counted as a successful empty catalog.

**Prepare.** Produce batches of 100, 100 and 25. Check that the union of their keys equals the 225 approved keys and the intersection of every pair is empty. Verify the actual files. A total of 225 alone can hide a missing item replaced by a duplicate. Preserve any already accepted batch unchanged.

**Interrupt.** Batch A has a receipt. Batch B timed out after a transfer was attempted. Batch C was never sent. Report A as delivered to the named destination only. Reconcile B before any retry. C waits for its own applicable permission. A request to resume local preparation grants no new sending authority.

For a smaller executor, expose only the [read-only state decision](../patterns/operator.md). A maintainer decides how to repair conflicting evidence. See [Ferry dispatch](dispatch/AGENTS.md) for a runnable miniature.
