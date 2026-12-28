# Reconcile a manifest

Each ID represents one approved item in this dispatch. Preparation must preserve the exact membership without repeating an ID. Receipts apply only to the named dispatch. Treat unknown outcomes as unresolved.

From this example folder run `python3 -I reconcile.py`. The [checker](reconcile.py) reads [batch.json](batch.json). It changes nothing.

* **BLOCK** means the evidence conflicts. Stop and identify the affected record.
* **RECONCILE** means the destination may already have an item. Obtain independent confirmation before any retry.
* **READY** means prepared with no unresolved transfer attempts. No permission to send is implied.
* **COMPLETE** means every approved ID has a matching receipt. This says nothing about what a passenger did afterward.

Report the IDs in each group, the highest consequence and the next permitted action. An expected hold is a successful check. Return code 1 means invalid evidence. Return code 2 means the record could not be read.
