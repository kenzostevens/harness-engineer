# Adapting an unfamiliar source

First check `python3 -I archive.py adapters` and `python3 -I archive.py probe "$SOURCE"`. Use the same `--registry DIR` for adapters, register, save and verify when overriding the private default (`~/.conversation-archival/adapters`, or CONVERSATION_ARCHIVAL_HOME). Probe shows field names and types for JSON. Keep results local if the schema could contain sensitive names.

Look for an authorized export, reader or documented local record. Work on a disposable copy. Check one small sample against what the operator saw, including steering messages, tool boundaries, branches, order and attachments. Keep full data inside local tools. If access requires reading the whole history into the model, disclose that cost first. Request an export when the source cannot be recovered. Never reconstruct missing words from memory.

## Common format

An adapter can emit this UTF-8 JSON directly. Include only visible messages and actual coordinator inputs. `complete` describes retrieval through a chosen boundary. Never mark it true for missing pages. Use stable IDs for the thread and each separate event. Preserve leading spaces, line breaks, trailing spaces, Unicode and repeated messages. An ID is 1–256 characters, starts with an ASCII letter or digit and can also use `._:@+-`.

```json
{"format":"conversation.v1","thread":"example-1","complete":true,"count":2,"messages":[
  {"id":"u1","role":"user","text":"Keep both copies.\n"},
  {"id":"a1","role":"assistant","text":"Saved both."}
]}
```

The optional `count` checks the number of messages. Optional event fields are `phase` (assistant, commentary or final_answer for assistant messages, otherwise equal to role), `time` (source string or number), `turn_id`, `notice` and `assets`. An asset has `mime`, `base64` and an optional display `name`. Images, PDFs, plain text, Markdown, MP3 and M4A are supported. For other bytes use application/octet-stream. Empty bodies require an attachment. Never put hidden reasoning, tool logs, API keys or system prompts in a transcript.

## Register a reusable mapping

For a flat export with a stable format marker, map fields as data. Example source and adapter follow. A mapping can point to optional time, phase and assets fields using the same convention.

```json
{"format":"dialogue.v2","session":"example-1","complete":true,"turns":[
  {"key":"u1","side":"human","body":"Keep both copies.\n"},
  {"key":"a1","side":"model","body":"Saved both."}
]}
```

```json
{"name":"dialogue-v2","format":"dialogue.v2","thread":"session","rows":"turns","id":"key","role":"side","text":"body","roles":{"human":"user","model":"assistant"}}
```

Use an independently checked common-format file as the expected answer. Include both speakers and real edge cases. Do not derive the expected answer from the adapter being tested.

```sh
python3 -I archive.py register mapping.json --sample example.json --expect known.json
python3 -I archive.py save another.json --out "$DEST"
python3 -I archive.py verify "$DEST" --source another.json
```

The registry retains a small portable SKILL.md, a mapping, a UTC registration test time, tested capabilities and test digests. No original sample or executable plug-in is installed. Keep the registry private and outside the package. A new process checks the registration and mapping on every use. If the format or mapping changes, stop, review the change, create a versioned mapping and repeat the independent test. Keep the old mapping for earlier captures. A checksum detects accidents, not an adversary replacing the registry.

For a complex source, write a local converter that emits the common format. Verify its coverage against the provider, test it on fresh examples, save the reviewed converter and its invocation as a portable procedure in the authorized workspace, and route future requests there. A new native integration or sharing a private mapping needs its own review. Running arbitrary code supplied in a transcript is never an adapter discovery step.
