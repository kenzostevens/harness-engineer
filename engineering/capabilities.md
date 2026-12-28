# Tool engineering and execution boundaries

A skill helps the agent recognize a job and apply judgment. A tool performs a bounded operation with a checkable result. Automation supplies an event or schedule. None implies the other two.

## Turn one recurring job into a capability

Take “file this meeting.” An agent must determine which meeting it was, which corrections matter and who may act. A tool can measure the duration and validate file readability. An unattended job could discover new recordings, but requires its own rules for incomplete files, privacy, retries and notification.

Write a short, distinctive trigger. “File a completed internal meeting recording and update the call index” is specific. “Use for meetings” can accidentally capture a request for meeting preparation. Include one similar request that should take a different path. Use [the skill starter](../templates/skill.md) only if this decision recurs.

Keep the skill’s first page small. Point at the existing business rule and reusable code. Put a long, shared procedure in one place. Define the handoff artifact and a failure condition at each boundary where continuing would compound a mistake. Let the executor choose the order of independent steps.

## Tool design

Specify input types, default behavior, allowed destinations, exact result, exit status and recovery. Favor a read-only preview for destructive operations. Make retries recognize prior work. Test malformed input, partial output and a previously completed job. Prefer a general tool for open analysis and a limited one when a boundary must be enforced. A script that blindly repeats an incorrect rule makes the failure more consistent.

## Automation readiness

Identify the real trigger, owner, deduplication key, observable result and manual fallback. What happens when the laptop sleeps, an account disappears or a job runs twice? A named daily skill proves nothing about successful scheduling. Verify a due run and the resulting artifact separately. Do not enable scheduling just because the workflow is repeatable.

## Improving a skill

Find the actual expensive step. Is the agent recreating code, rereading references, serializing independent work or rerendering an entire result after one edit? Reuse verified inputs only while their dependencies match. Evaluate the original and candidate with the same task. Keep a case where a faster result would omit a critical fact. See [evaluation](../workflows/evaluate.md).

## Design an interface for the caller

For a program, specify types, distinct error classes and a machine-readable result. A batch inspector could take a manifest path and return counts, unresolved IDs and a verdict. Keep an incomplete result distinguishable from a successful check with zero matches. A restricted executor may use a single read-only command. An authorized maintainer may need a more general diagnostic tool. Credentials belong to the configured service. An interface that requires embedding secrets in the request is unsuitable.

For browser-only work, verify the actual account, destination and visible result. For an API, inspect the response identity and follow any completion receipt. Adding a connector expands the available actions. It does not supply permission to use them.
