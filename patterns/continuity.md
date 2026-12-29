# State that survives a lost conversation

Start with [one current record](../templates/current.md). It should answer the active purpose, last verified action, next safe action, owner and any block. Update when the answer changes. If interrupted during a long task, record the boundary before the next consequential operation. The newest log entry could be a backup, not the latest business event.

## Return after an interruption

During authorized work, leave the next reader enough evidence to tell where a draft ends and a confirmed result begins. A change of direction, an expensive read, an irreversible step or a handoff can justify a checkpoint. Honor an immediate stop first. Avoid logging routine tool calls.

1. Check the current request. Who owns this work now? A pause survives compaction. A new conversation, available quota and a historical instruction to continue grant nothing. For status only, report the position without writing.
2. Compare the checkpoint with the actual revision and the evidence for its last effect. A later correction can invalidate one conclusion while leaving others intact. If a writer is still publishing a change, the note and its generated view can briefly disagree. Recheck the affected records. Do not take over another writer's work or regenerate anything during inspection.
3. Identify what is confirmed, what remains uncertain and the first action still permitted. Reconcile [unconfirmed operations](runs.md) with the receiving system. Retain consumed limits, reservations and pending checks. A repeated local event ID alone cannot settle an external effect.
4. Reopen the smallest relevant source when evidence is missing or contested. Use the [conversation index](../workflows/archive.md) for exact wording when available. Keep requested full study possible. If the source is unavailable, name the gap and continue only independent, authorized work.

**Example.** A gallery's calendar moved a talk to Saturday. The leaflet draft says Saturday, the approved sign still says Friday, and a print request timed out. A returning editor can confirm the revised calendar without claiming the sign was approved or the printer got it. On a request to correct the leaflet, check the date in its export. Leave the sign and the print job alone. A later receipt can settle the print question without another order.

On an ordinary return, the current record can serve as the entire [handoff](../templates/handoff.md). Add a separate document only when a new owner or a different audience needs one.

## When one file stops working

* **Board.** One home for open workspace work. A row carries a plain task, owner, trigger, result and pointer to evidence. Active work, waiting on a named condition, explicitly parked items, recurring duties and untriaged ideas have distinct meanings. A parked idea only returns under the owner’s stated condition. Collapse closed rows and keep detailed history off the normal startup route.
* **Project brief.** Why this project exists, what changed between eras, local vocabulary and settled decisions that must not be revived. Update when meaning changes. Leave present status to the board.
* **Log.** Dated events with the author, artifact, result and limits. Tell a reader which end is newest. Link from the board to the relevant event when recent activity is unrelated.
* **Decisions.** Preserve what was approved, why, what replaced it and the scope. Put current instructions where they will be used. Keep the old reasoning available by reference.

Separate project chores from business records. A task to fix a billing form belongs on a board. A customer’s billing status belongs in the system that observed it. Never make a manually maintained mirror the authority by accident.

Keeping a decision open is sometimes the job. A [recoverable comparison](exploration.md) can preserve a promising direction without adding it to the work queue. A stable request such as “read the current cut” should follow the live selection. Keep historical citations fixed. After a revision, follow the ordinary request to its actual target and check any generated view against that selection.

## Recovery question

An agent opens the project after two sessions have passed. Can it say what remains open, what changed since its last checkpoint and what must not be repeated? If it needs a full chat transcript for this, capture that missing decision at the source. If the board and log conflict, check actual evidence, preserve the discrepancy and correct only within scope.
