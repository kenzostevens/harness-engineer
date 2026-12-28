# Workflow orchestration

Start by identifying which actions depend on the same input or write the same output. A single operator following a short procedure is often sufficient. Add a separate runner only when reliable scheduling, state transitions, branching or concurrency justify it.

## Model a recurring job

A recording arrives. Confirm it is stable and belongs to the meeting before processing. Independent work can then extract visible headings and prepare the approved names glossary. Both inform a transcript. If they disagree about a speaker, mark the speaker uncertain. A final review compares the transcript against the recording. Filing is separate from sharing.

If a user requests a draft only, stop before filing. If the transcription service is unavailable, retain a verified input reference, report which sections are missing and use a permitted fallback only if its quality class is clear. Do not present a fallback draft as a checked final record.

## Decide where order matters

Identify hard dependencies, safe parallel branches and the join condition. An irreversible write waits for identity, approval and acceptance. Independent research can proceed when that does not consume unapproved resources. Give integration to a named coordinator. At the join, make conflicting results visible and reject incompatible input revisions.

A trigger must resolve one job identity. Specify duplicate detection, limits, ownership on failure, a pause mechanism and evidence from a due run. A scheduled reminder, a fired process and a delivered result are different states.

Test the missing input, interrupted step and late correction. When the executor struggles to choose the next state, simplify the transition rules or move the transition to code. Use a [stage record](../templates/stage.md) at each boundary that needs durable recovery.
