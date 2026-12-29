# Memory and state management

A new reader should be able to tell which fact they need and where to check it. Last edited, last observed and effective date can all differ.

| Question | Authority | Update rule |
|---|---|---|
| What is true now? | Current checkpoint or transactional state | Replace the live value on a confirmed transition. |
| What happened? | Dated event log | Append an observation. Preserve corrections as later entries. |
| Why was it chosen? | Decision record | Record alternatives, reason and supersession. |
| What remains open? | Board, work queue or issue tracker | Update on creation, handoff, closure or explicit pause. |
| What are we trying to achieve? | Strategic brief | Revise when the mission changes. |
| Where can execution resume? | Last committed step and side-effect receipt | Advance at a safe boundary, including partial failure. |
| What have we learned? | Claim or subject page | Reassess when new evidence or conflicts arrive. |
| How did the files change? | Version history | Commit coherent changes, keeping confidential inputs out. |
| What did the operator say? | [Conversation archive](../workflows/archive.md) | Capture the selected branch and cutoff without editing the words. |

One short record may serve several responsibilities. Separate them when they have different owners, retention needs or update frequencies. A dated report cannot silently displace the current queue.

## Select persistence by failure mode

* Markdown works for human review and one writer. Keep a single current block, link to evidence, and move settled history off the ordinary read path.
* A structured record helps validation and generation. Use a temporary file and replace after checking when interruption could corrupt it. For competing writers, coordinate ownership or use transactional storage.
* Use SQLite for local multi-step jobs with uniqueness and transactional requirements. Commit the item status with the durable result when possible. Cross-system actions still need reconciliation.
* Use the receiving service as authority for its own actions. A frozen local receipt records what was observed at that time. A versioned repository protects tracked artifacts only.

## Recover without looping

Record the job identity, last confirmed input and output, unconfirmed action, next source and stop condition. For long media or research, keep a small coverage register of item, interval, result and unresolved question. Persist the next unread range. If repeated work produces no progress, change the failed method or report the blocker. Do not reopen the entire archive merely to find your place.

A returning agent must compare the checkpoint with actual files and any external effects. Restore only the context needed for the next decision. The [continuity pattern](../patterns/continuity.md) explains how to split a growing record.

## Resume a long source

For a long read, bind the position to the reader, source edition and representation used. Save the last confirmed range, any gaps and the first unread position. A new extraction can move paragraph numbers even when the underlying book is unchanged.

If the text ends on page 37 and page 38 yields only a figure, keep 38 open until the figure is checked in a suitable viewer. A later reader can use the earlier finding as evidence and must describe their own coverage accurately. On an edition change, retain prior coverage with the old edition, compare affected ranges and reopen uncertain ones. A requested complete reread still starts at the beginning.
