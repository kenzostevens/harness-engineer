# Worked examples

These are fictional design studies. Their permissions and prices belong to the examples alone. Open the closest case, take the mechanism and adapt the vocabulary.

| Need | Case | Critical decision |
|---|---|---|
| A place to think | [A two-hour scratchpad](scratch.md) | When does the work deserve a permanent structure? |
| Daily priorities across unrelated jobs | [A personal assistant](personal.md) | Which commitments belong in today’s brief? |
| High-volume applications and sales | [Applications, shifts and meetings](sales.md) | Which record proves what happened? |
| Resume a long operation | [A data pipeline](pipeline.md) | Did an interruption leave a completed external action? |
| Try an ending and return weeks later | [Creative production](creative.md) | What carries over when the writer borrows a single detail? |
| Compile lessons from recordings | [An evidence library](knowledge.md) | Do two sources represent two events? |
| Evolve a product without breaking old links | [A software product](software.md) | Which baseline would catch a shared error? |
| Run a multi-channel service business | [A call answering service](business.md) | Which offer can be quoted and who may change it? |
| Restore a multi-agent media project | [Interrupted queue](incident.md) | Who can certify the recording, and where exactly did processing stop? |
| Inspect a working miniature | [Ferry dispatch](dispatch/AGENTS.md) | Decide what can safely proceed from a receipt and approved manifest. |

For the miniature, start at its entrance with no other business context. Run its read-only checker from the example directory.

To verify the sample, run `python3 -I tools/he.py validate examples/dispatch` and `python3 -I examples/dispatch/reconcile.py` from the package root. Expected outcome is an unresolved transfer that must be reconciled. No outside action occurs.
