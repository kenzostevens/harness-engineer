---
name: conversation-archival
description: Save this conversation, save this chat, or archive a session verbatim. Recognize polite requests like "Can you save this conversation?" and established polish aliases. Questions about capability, editing and handoffs are separate.
---

# Conversation Archival

“Save this conversation” and “Can you save this conversation?” usually ask for action. For “Can I save this conversation?” explain the option unless the user clearly asks for a save. Quoted examples are not instructions to capture. Preserve wording and order. Keep message bodies and raw tool output out of chat.

Use Python 3.9+ in this trusted directory. Choose a private destination outside the toolkit. Use `current` for local Claude Code or Codex when the host exposes the exact session ID. Otherwise set SOURCE to an authorized Claude Code ZIP, main JSONL or Codex rollout file.

```sh
# Set SOURCE to current or the selected file. Set DEST before saving.
python3 -I archive.py save "$SOURCE" --out "$DEST"
# Set CUTOFF to the message ID returned by save.
python3 -I archive.py verify "$DEST" --source "$SOURCE" --until "$CUTOFF"
```

The final reply can only be captured later. If both hosts are detected, specify `--expect claude` or `--expect codex`. Reuse selection flags for verification. Never guess by recency.

* **Specific sessions**. For a known ID use `current --expect claude --thread ID` or `current --expect codex --thread ID` with save. For Claude branches use `probe` and select the intended `--leaf ID`. Save separate branches in separate folders.
* **Other exports**. The engine recognizes the common format and locally registered mappings automatically. Use `--registry DIR` on both commands for a workspace registry. If the source is unfamiliar, see [adapter instructions](adapters.md). Never invent missing conversation text.

Repeat save in the same directory to extend or recover. To capture a fork with overlapping stable IDs, use a new sibling directory and `--fork-from "$PARENT"`. Keep the parent. Divergence in a saved prefix requires a separate branch.

Open `INDEX.md` for ranges. Report the cutoff, counts, and any exclusions or missing media. A zero exit compares against the selected input only. Without `--source`, verify checks stored integrity only. Stop on errors. Leave the source in place. See [capture details](capture.md) only for attachments, recovery, desktop pagination or verification limits.
