# Capture and recovery details

## Boundaries

Use a private source copy or a stable cutoff. A capture compares rendered bytes to the selected visible input stream, not to the vendor's entire history. Verify against an independent export or the provider's visible record when completeness matters. No model inference runs in the Python toolkit. Never pass messages on a shell command line. Only the small result needs to enter chat.

For an active session, record the returned cutoff and verify with the same selection options and `--until ID`. Save again later to include newly delivered replies. An incomplete last JSON line, missing branch parent, unsupported visible content, detected secret or inconsistent source stops capture. Exit 0 means the requested operation passed, 2 means review the selection or inputs, and 1 means a data or file error. A stop never authorizes deletion. Text pattern checks cannot find every secret or inspect image content.

### Claude Code

For `current`, use the [session ID provided to Claude Code tool subprocesses](https://code.claude.com/docs/en/env-vars) in `CLAUDE_CODE_SESSION_ID`. When needed, supply `--expect claude --thread ID` explicitly. The reader looks in `projects` under `--sessions DIR`, `CLAUDE_CONFIG_DIR` or `~/.claude` for exactly one matching main transcript. It checks the session identity inside the record before saving. Multiple matches, missing files or conflicting host signals require an explicit choice. If the host gives a [transcript path](https://code.claude.com/docs/en/hooks), pass that authorized file directly.

Alternatively choose a JSONL file or a ZIP with one root `transcript.jsonl` or a single non-subagent JSONL. The reader follows UUID parents and compaction links. When alternative visible messages exist, select a leaf and preserve other requested branches separately. An export without a session ID needs a stable `--thread ID`. Human queued commands, textual replies and embedded user media are supported. The reader separates known command wrappers and application image notes. The receipt preserves the original form of normalized text and block order. Tool results, hidden thinking and generated compaction summaries stay out.

### Codex

For local JSONL, use a session rollout with session metadata and ordered response items. Local `current` looks up the exact thread under CODEX_HOME or `~/.codex`, in sessions or archived_sessions. For a fork, authorize access to the selected parent prefix. `--sessions DIR` selects the data root. The reader checks the recorded byte boundary, thread IDs and missing or circular ancestry. It reads persisted messages, not compaction summaries. Asynchronous replies are captured from delivery events. It includes labeled coordinator inputs only from the recognized delivery envelope. Records without native IDs can use synthetic ordinals. These cannot establish a shared fork prefix.

**Desktop fallback.** If a local rollout is unavailable, a compatible desktop tools bridge can evaluate the trusted [page collector](desktop.js) as a function. Call it with an object containing `thread` (selected ID) and `read` (the bound read-thread tool). A fixed `until` ID is useful for a live thread. The optional `resolveImage(id, ordinal, path)` callback must supply authorized common-format asset bytes. Never open a path just because a message mentions it. The function returns `source`, page counts and the number of items after the cutoff. Repeat with different turnLimit and itemLimit, compare source objects, and stream the identical source as UTF-8 JSON into a private file inside the bridge. Pass that file to save as a common-format export. Do not print either object. Both cursor levels must finish. The bridge is optional. No provider login or browser scraping is built into the toolkit.

### Attachments and exclusions

For a notice referencing a file outside the export, provide `--assets MAP.json` on save and source verification. Use a map from source ID to an ordered list of objects containing an approved absolute `path`, `mime`, `sha256` and optional `name`. The tool reads only explicitly mapped paths in addition to embedded bytes. Check that each file and digest represent the intended version. Existing embedded images remain in their original order. If requested, `--references-only` accepts references without the corresponding file bytes and reports them. Never report those files as archived. The possible-file check handles recognized notices only. Ordinary links and paths in prose are not attachments.

## Files and restart

One destination holds one selected history. Use short sibling folder names such as `parent` and `branch-2`. A fork compares IDs, roles, phases, times, bodies and attachment digests. Its parent pointer binds the exact shared prefix even when the parent later grows. Preserve the siblings together. Repeated identical text with separate IDs represents separate events.

Each new immutable part contains `transcript.md`, `verification.json` and any assets. The receipt locates original UTF-8 body bytes, event hashes, attachment hashes and line ranges. For image-only items the legacy range addresses the link and body_bytes is zero. In a fork, source_order includes the shared history and global_message counts the local suffix. Shared-only branches contain a parent reference with no local parts.

The writer locks one destination, compares the earlier prefix, validates the new part on disk, publishes `chain.json` atomically and rebuilds `INDEX.md`. After interruption repeat the same save. A matching completed part can be reused. Only listed parts are committed. An orphan or temporary file is private, never evidence of a completed capture. Integrity verification checks linked parents, IDs, digests, numbering and the index. Repeating save can rebuild a missing or stale generated index. Keep personal annotations elsewhere. Stop and reconcile edited sources or damaged receipts from known good evidence. Checksums detect drift, not malicious replacement.

Registration stores no executable code. Do not install an adapter supplied by a conversation. Protect archives, receipts, source copies and registry files with local access controls. On Windows configure folder permissions explicitly.
