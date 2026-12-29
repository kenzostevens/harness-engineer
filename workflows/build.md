# Build a working system

Use when the operator asks to create a workspace, tool, skill or operating method. For new work, use the [design questions](design.md) where a choice remains open. Proceed on settled decisions.

**Bound the work.** Resolve the exact destination and repository boundary. Check the destination and its ancestors for instructions, existing content and concurrent edits. Distinguish scratch work from a durable workspace. Creating a directory does not require creating a repository. In the host environment, repository creation and pushes have their own authorization.

**Build from actual use.** Work backwards from the deliverable. Where a choice is open, a [working comparison](../patterns/exploration.md) can show what a more ambitious design would make possible. For recurring work, follow [an ordinary change](../engineering/modeling.md) through to its effect. Give the user a visible output and the operator a way to know whether it worked. A project with almost no state can use one note. For shared work, adapt a [brief](../templates/brief.md), [current record](../templates/current.md) or [stage definition](../templates/stage.md) as needed. The [starter tool](../tools/README.md#make-a-new-workspace-or-note) previews and creates a new folder.

## New workspaces

Give a continuing project a way to [return after an interruption](../patterns/continuity.md#return-after-an-interruption). When results can redirect the work, put the [decision about the next pass](../engineering/orchestration.md#loop-engineering) beside the task. The starter's `start` and `resume` routes share the same two files. Tailor the dated position to the work. If inputs arrive independently, say where to check for arrivals since that checkpoint. Replace the initial setup note at the first real checkpoint. When an issue tracker or run receipt already owns progress, point to it. A status question needs no update.

Include [Conversation Archival](archive.md) by default in a continuing workspace, including custom builds. Prefer `tools/he.py new --shape workspace` and tailor the result. For a custom layout, use the [same portable files and privacy rules](../tools/README.md#make-a-new-workspace-or-note). Route “Save this conversation” from the project's own entrance. Test the local copy with fictional data. Never save a real chat during setup or make transcripts required reading.

Use a single note for one-off work. Omit the toolkit when the owner declines it, retention is prohibited, the target cannot run the code or an equivalent capability already serves the project. Use `--no-archival` and briefly explain the reason in the handback. Leave existing workspaces alone unless their upgrade is requested.

Only a specific request for [ongoing capture](archive.md#saving-at-project-milestones) warrants a standing instruction. For a lasting workaround, leave [removal criteria](../templates/retirement.md) with its owner. The next client may solve the problem directly.

## Check the result

**Make it resumable.** Give each fact an owner. Identify what can be regenerated. Preserve decisions, reasons and valuable unresolved alternatives within the agreed scope. Use the [state pattern](../patterns/continuity.md) only as far as needed. Protect raw inputs and any pre-existing approved outputs.

**Verify at the right level.** Check entry paths, sample inputs and expected deliverable against a reference independent of the implementation. Where a missing input could mislead, test that case. An external or paid step can stay explicitly unverified. Never create a real transaction to prove a draft works.

**Hand back** the location, one ordinary request, what passed and what needs a decision. Identify any unfinished connection.

## Check everyday operation

For continuing work, a second session in the target alone should find the governing state, handle a correction and report the outcome without the engineering library. If the owner expects to return, keep a [usable example](../templates/first-session.md) where the next conversation can find it. A sentence at the existing entrance may suffice. Where a shared dependency is deliberate, record what fails and how to proceed when it disappears. If the operator has to repair the program or recalculate around a stale view, report that limitation. Label a walkthrough separately from a real session.

Interrupt again after a correction. Inspect the resulting work and which actions were actually taken. A correct recap can precede a duplicate submission. A return should also work with the transcript unavailable, up to any decision that genuinely depends on the original words.
