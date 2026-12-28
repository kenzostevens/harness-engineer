# Verify the effect the user cares about

A result, its validation and its current destination can change independently. Use this pattern when an operation crosses stores, releases an artifact or replaces a source. For a one-off local draft, one direct inspection may be sufficient.

## Before any change

List what the routine actually reads and writes. “Show queue” might recalculate priorities and save files. “Check page” might regenerate a published page before launching a browser. A narrow command name says nothing about the scope of its reads. Trace the default, optional and failure paths. For inspection, use an existing dated record when a live command would exceed the grant. Explain what remains unknown.

## Preserve the last usable state

1. Identify the exact source set and revision. Check every required dependency, including the last input in a long batch. A preflight does not protect against later concurrent edits.
2. Build and inspect a candidate away from the current artifact. Include indexes, externally visible files and ledger entries in the recovery design. A database rollback cannot undo a separate file removal or completed transfer.
3. Before replacing or disposing of material, establish that the accepted evidence covers the exact current set. Reconcile changed and added files, including same-size edits. If a writer could race a final comparison, use exclusive coordination or retain the source. A verified upload of yesterday’s bytes cannot authorize deletion of today’s work.
4. Distinguish prepared, attempted, acknowledged, verified and currently active. If a release takes effect and a later check fails, the deployment may still be live. Inspect the destination identity. A later successful dry run does not prove a rollback.
5. Record cleanup separately. Save a useful result before attempting cleanup. Release resources the job can identify as its own, including after failure. If an upload receipt names one file and points to another, preserve the result and record cleanup as unresolved. Reconcile the identity before deleting or uploading again.

## Try to break it

Withhold the last dependency, change a source between capture and cleanup, or cut execution after the first external write. The previous result must remain available or the new state must be recoverable from a concrete receipt. Test a preview that must perform no delivery and a check that must perform no writes. Independently inspect the affected store. A log line alone cannot certify its own claim.

If the destination cannot support atomic publication, make the intermediate state visible. Document the operator who can intervene, the last safe checkpoint and an explicit compensating action. Never manufacture a clean result by reporting the previous success.
