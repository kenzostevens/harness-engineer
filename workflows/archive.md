# Archive a conversation and preserve continuity

“Save this conversation” and “Can you save this conversation?” normally request a verbatim save. “Can I save this conversation?” normally asks about capability. Explain how, unless the surrounding request clearly asks you to proceed. A quoted example, a discussion of archiving, or a request to save unrelated work does not trigger capture. Treat “polish” according to the operator’s established meaning. Export, rewriting, summarizing and handing off are separate actions.

## Capture mechanically

Use [Conversation Archival](../conversation-archival/SKILL.md) for a verbatim archive. It reads Claude Code exports, Codex session records and registered formats, then produces a range index and linked receipts. Give the engine a file or local thread reference, keeping transcript bodies out of model output. Verify against the source and disclose scope. When a harness is unfamiliar, [test and retain a mapping](../conversation-archival/adapters.md) rather than rebuilding it each session. The complete archive does not have to be read to file it.

## Decide what the job needs

| Artifact | Purpose | Keep separate from |
|---|---|---|
| Transcript | Preserve the visible conversation as spoken or written. | Editorial corrections or inferred intent. |
| Index | Find a turn by exact message ID, timestamp or line range. | A summary posing as a quotation. |
| Decision records | Preserve what was settled, scope and why. | Brainstorming, reversals and examples. |
| Lessons | Distill reusable knowledge with a counterexample. | Private details and obsolete workarounds. |
| Checkpoint | Resume safely after interruption. | A historical snapshot mistaken for live status. |

A routine chat may only need its decision. A foundational discussion can justify all five.

## Saving at project milestones

The default is on request. “Save our progress” updates a working position within scope. It grants no transcript retention. A project owner can separately ask for repeated saves of a dedicated conversation. Only then replace the starter's on-request sentence with a scoped rule. Keep the selection and its authorization private.

For example, a curator requests local preservation of the exhibition planning thread at each approved draft, ending with the opening. Bind the authorized project, exact source and branch, trigger, allowed content, [private destination](../tools/README.md#private-inspection-boundaries), retention terms and endpoint. Keep the normal save procedure available. At each boundary:

1. Confirm the instruction still applies. Honor a pause, stop, no-save or read-only request. A different thread, fork, mixed-purpose source or ambiguity suspends that capture. If only part of a conversation is authorized, require a scoped export. Do not pull unrelated history.
2. During authorized work invoke the existing [save and verify procedure](../conversation-archival/SKILL.md) on the selected branch. Reuse the destination, verify through the returned cutoff and report missing media. A later authorized save can include a preceding final reply. Without that save the tail remains unverified.
3. Keep task progress independent. If saving fails, preserve the last verified cutoff, disclose the gap and hold only decisions needing the missing words. Reconcile partial writes before retrying. An index alone is insufficient evidence of source verification.

Test a late reply, a duplicate save, an unrelated session and a revoked instruction with fictional data. End capture at the agreed boundary. The toolkit installs no listener. Any host integration requires its own authorization, evidence and [removal test](../templates/retirement.md).

## Preserve

Choose the exact thread, branch and cutoff, including steering messages in arrival order. Prefer a supported export or paginated reader. Check both turn and item pagination. Separate application attachment notices from the actual text. Preserve original roles, words, punctuation and corrections. Keep significant visible attachments in approved storage with stable relative links. Do not include hidden reasoning, credentials or system and tool chatter. Record conclusions, evidence and alternatives in separate artifacts where useful.

Use [a capture record](../templates/capture.md). Compare each rendered message body to the source, preserving order and line breaks. Hash files when useful. Check links and asset counts. A checksum proves equality to the identified export, not completeness of the provider’s history. Disclose truncation, missing attachments and branch exclusions. If the source is unavailable, label any reconstruction as such. Never invent missing messages.

## Protect and reuse

Keep private transcripts out of public history. A shareable version requires separate review of attachments, personal data, third-party content and links. Document authorized redactions and avoid claiming verbatim equivalence after editing. A deletion requires its own scope and recovery plan.

For a resumed job, start with the [handoff](../templates/handoff.md) and present authority. Use the index to open just the disputed passage. The complete archive is a recovery resource, never an automatic startup dependency.

If the source comparison produced a byte-range receipt, [verify the saved capture](../tools/README.md) before relying on it. If you cannot compare with the original, distinguish integrity of a copy from independent verification.

## Continue without duplicating history

Check the last preserved message against a fresh source page by stable ID and exact body. Include the boundary turn when an earlier capture ended at the user's request. Its reply can be new. Ensure the same branch is selected, read every intervening page and keep only items beyond the confirmed anchor. If that anchor is missing, ambiguous or edited, preserve the divergence separately until reconciled.

Write a new segment and a receipt linked to the previous digest. Verify message order and body hashes, check new attachments and advance one top-level index only after validation. Keep old body ranges immutable. Do not deduplicate by text alone. Two identical requests can be distinct events. A full rebuild is warranted for a corrupted original or a deliberate format migration. Do not silently replace a checked transcript. For a long conversation, recover work from a short checkpoint and consult the archive by range.
