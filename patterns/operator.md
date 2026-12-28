# A constrained operator

Use for a repeatable bounded job where incorrect improvisation is costly. Preserve a separate maintainer role. A document can record decisions already made. It cannot make an uncertain judgment true.

## Example dispatch

Task — verify a prepared batch. The operator reads the manifest and the existing verification result. It may check the named batch only. It may not repair data, widen scope, change program settings or deliver anything. The tool reports one state.

| Observed state | Permitted response | Evidence returned |
|---|---|---|
| READY with matching input identity | Return “ready for owner review.” | Batch ID, verified count and result location. |
| MISSING or DIFFERENT | Stop and return the discrepancy. | Expected and observed input identity. |
| DELIVERED | Do not resend. | Existing receipt. |
| UNKNOWN, ambiguous or contradictory | Ask the maintainer to reconcile. | Last safe step and conflicting observations. |

Use exact action names and one good and one blocked example. Do not give the operator an override just because a more capable model exists. Restrict actual tool permissions where possible. An instruction to stop is a weaker guarantee than a tool that cannot perform the forbidden action.

An escalation on a real mismatch is successful operation. A “success” obtained by guessing is failure. If the operator repeatedly encounters a case outside the table, investigate its cause before expanding the permitted actions.
