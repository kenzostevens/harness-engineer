# Workflow orchestration

Start by identifying which actions depend on the same input or write the same output. A single operator following a short procedure is often sufficient. Add a separate runner only when reliable scheduling, state transitions, branching or concurrency justify it.

## Model a recurring job

A recording arrives. Confirm it is stable and belongs to the meeting before processing. Independent work can then extract visible headings and prepare the approved names glossary. Both inform a transcript. If they disagree about a speaker, mark the speaker uncertain. A final review compares the transcript against the recording. Filing is separate from sharing.

If a user requests a draft only, stop before filing. If the transcription service is unavailable, retain a verified input reference, report which sections are missing and use a permitted fallback only if its quality class is clear. Do not present a fallback draft as a checked final record.

## Decide where order matters

Identify hard dependencies, safe parallel branches and the join condition. An irreversible write waits for identity, approval and acceptance. Independent research can proceed when that does not consume unapproved resources. Give integration to a named coordinator. At the join, make conflicting results visible and reject incompatible input revisions.

A trigger must resolve one job identity. Specify duplicate detection, limits, ownership on failure, a pause mechanism and evidence from a due run. A scheduled reminder, a fired process and a delivered result are different states.

Test the missing input, interrupted step and late correction. When the executor struggles to choose the next state, simplify the transition rules or move the transition to code. Use a [stage record](../templates/stage.md) at each boundary that needs durable recovery.

## Loop engineering

Use a feedback loop when each result can guide the next choice. A fixed batch may need only a check against its manifest. A timer can prompt a check for work. The current grant determines what may run.

**Before closing a consequential question**, compare the answer with the user's aim. What could be missing even if every check passed? Choose the comparison most likely to change what the user can do. A slow investigation may take several steps to reach that comparison. If another pass would repeat the same evidence, [bring the findings together](knowledge.md#carry-a-correction-forward), change approach or set that question aside. Keep a sound answer when it survives a challenge.

**A museum asks why visitors abandon an audio tour.** Three reports blame the introduction. All use the online player. Check whether offline sessions reach the dashboard. If they are missing, limit the finding to online listeners. If both groups are covered, compare where each stops. A playback test can confirm a broken transition. To claim an edit helped visitors, check actual visitor outcomes on evidence beyond the sample used to select the edit.

If the owner now prioritizes offline access, revisit a device fault set aside because it affected few visitors. A late online report may still be accurate yet answer the old question.

**Know when to finish.** “Take up to an hour” sets a limit. “Observe for an hour” specifies coverage. Complete the promised checks and pursue useful leads within scope. Finish when further work would add no value to the decision. At a hard limit, report what remains unchecked and where to resume. On pause, stop initiating work. [Reconcile outstanding effects](../patterns/runs.md#after-interruption) before any authorized retry.

An investigation can be complete while the answer remains conditional. Name the missing fact and what it would change. For continuing work, use the [current record](../patterns/continuity.md) to preserve the result, outstanding checks, spent allowances and reason to continue or stop. A short job can use its checked result as the checkpoint.

If the method repeatedly fails, [test a repair](../workflows/evolve.md) only within maintenance authority. Preserve the original failure and check a different case and an unaffected one before adopting the change.
