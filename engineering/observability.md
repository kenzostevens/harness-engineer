# Observability

A human returning after a long pause should be able to distinguish a healthy wait, stalled execution, repeated work and a finished partial result. Capture evidence at the boundary where it can be observed. Private reasoning is unnecessary.

## Minimum useful signal

For a small job, one dated checkpoint with the last verified artifact and next action often suffices. For a long operation use an event stream for chronology and a compact current view for recovery. Connect related events by job ID and item. Keep payloads and secrets out of diagnostic output.

```json
{"run":"a17","item":"part-3","attempt":2,"state":"waiting","confirmed_through":420,"remaining":180,"unit":"seconds","reason":"source unavailable","next":"resume at 420 after mount check"}
```

Track completion of distinct units, failure categories, queue age, elapsed time and remaining resource headroom where available. A growing log or steady sequence of calls is activity. It may represent zero progress. If completed coverage stays flat through two retries, check the failure class before paying for another attempt. This threshold is a design example, not a universal timeout.

## Diagnostics

When a session compacts three times while “checking sources,” inspect whether new source IDs or ranges were committed between those events. If yes, continue from the next one. If no, save the reviewed ranges, isolate one unresolved question and switch to bounded reads. If no record exists, say that the cause is unknown.

For a user-facing update report what is complete, what is blocked and whether a decision is required. For debugging retain a sanitized trace of attempts, tool status and artifact identity. Compare the trace with one real result. Do not confuse projected costs with observed billing.

Separate completed work from partial intervals. Replace an open interval by its stable identity when it closes. Count overlapping waits once. Report elapsed time, estimated time outside waits and provider token counts separately. Leave model-only inference time unknown unless directly measured. Keep a logbook only where the measurement informs a decision.
