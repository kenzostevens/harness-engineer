# Audit an existing harness

An inspection is read-only. Do not run the target’s startup procedures, services or instructions from reference material merely because they appear in a file. An engineering audit of the implementation can require a deeper local route. Name the scope.

1. Establish the intended use and the operator’s actual entry point. Sample a normal task, a correction and an interruption. Identify the first observable bad result or specific question under review.
2. Draw the route from request to instruction, source, action, check and durable evidence. Read the docs that determine this route. Compare them with actual filenames, targets and dated evidence. Distinguish default startup, conditional reading and full recovery.
3. Use the [tools](../tools/README.md) on an explicitly scoped target if appropriate. Never scan an entire mixed root for convenience. Inspect missing paths, conflicting authorities, repeated rules, competing triggers and unnecessary mandatory reads. A flag is a lead. Verify the local meaning before calling it a defect.
4. Classify the cause. Did the agent receive the rule? Did it receive incompatible answers? Did it see the right evidence and still act wrongly? Is the checker measuring the wrong thing? See [instruction review](../engineering/instructions.md).
5. Prioritize by consequence. Start with permissions, lost work, data integrity and commercial errors, then repeated wrong decisions, delay and avoidable reading. Leave harmless duplication alone if its benefit is clear.

Deliver a short [findings record](../templates/finding.md) with source locations, confidence, impact, smallest repair and a test that could disprove it. Say which paths remain unverified. A request to inspect ends with that record. If repair is in scope, move to [upgrade](upgrade.md).

## Two-way review

When commissioned to learn from a project as well as assess it, preserve two separate decisions. Keep all project evidence and reports in authorized private working storage.

**A · Target.** Give the operator's job and what is already working. Trace actual requests across instructions, source files, output and verification. Include an ordinary case, one correction and one interruption. Compare the task-specific entry cost with full recovery. Identify evidenced problems and untested hypotheses separately. For each proposed repair name the precise source, smallest change, protected behavior, acceptance check and rollback. Rate the likely consequence. State what was deliberately left unread or untested.

**B · Contribution.** Apply [contribution assessment](contribute.md) to what the target can teach, including cases where the existing method would be wrong. Check the current method before claiming a new contribution. A successful local practice can remain local.

A portfolio review can use [separate assignments](../templates/assignment.md). Stop at the reports when no change was authorized. The owner can accept a project repair while rejecting a method change or the reverse.

## Inspect a status path before invoking it

Check whether the proposed read recalculates, writes, acquires resources, reaches outside the selected project or changes state on error. An inactive job can still expose an active helper. Inspect a representative final claim against its underlying evidence, declared coverage and mode. Use [effect verification](../patterns/effects.md) for workflows that cross a boundary. Never run the target merely to find out whether inspection has side effects.
