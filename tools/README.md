# Local workspace tools

Run from Harness Engineer with Python 3.9 or later. The [command](he.py) uses the standard library by default. Read-only modes never execute the target’s scripts, send its text to a service, invoke another model or initialize Git. Point at a single authorized workspace. A report may contain filenames. Keep it local.

## Read before changing

```sh
python3 -I tools/he.py inspect .
python3 -I tools/he.py context . AGENTS.md workflows/build.md
python3 -I tools/he.py context . 'AGENTS.md#L1-L10'
python3 -I tools/he.py links .
python3 -I tools/he.py instructions .
python3 -I tools/he.py skills .
python3 -I tools/he.py skills . --manual templates/skill.md
python3 -I tools/he.py dependents . core/method.md
python3 -I tools/he.py freshness .
python3 -I tools/he.py validate .
```

| Command | What is actually checked |
|---|---|
| inspect | Markdown size, entry locations, largest documents and omitted directory count. |
| context | Words, characters and UTF-8 bytes for the selected text or inclusive lines after stripping an initial byte order mark and normalizing newlines to LF. Use raw file hashes for exact identity. Exact duplicate arguments count once. Overlapping ranges count twice. |
| links | Common inline Markdown links, percent-encoded paths, angle-bracket paths, basic heading fragments, line anchors and standalone Markdown imports. Code samples are skipped. |
| instructions | Line locations of categorical terms, repeated long lines and simple opposite directives in manuals, skills and CONTEXT files. Review the real meaning yourself. |
| skills | Portable Markdown targets linked from entry files, README or INDEX under skills, workflows or procedures, optional explicit --manual paths, and simple native SKILL.md front matter. Flags missing targets and repeated exact triggers. Discovery by a real client is a separate question. |
| dependents | Direct and transitive incoming Markdown references for one named file. Excludes external consumers, scripts and dynamic paths. |
| freshness | Evidence headers in intelligence notes outside README files. A passed reminder produces a review note, never automatic deletion. An incomplete header is an error. Use --as-of YYYY-MM-DD to replay an assessment. |
| validate | Declared entry, required files, navigable Markdown, declared reading paths, check descriptions, optional word budgets, supported links and skills. Does not execute check descriptions. |

Use `--json` for complete structured output. Human output shows the first 24 findings. Exit 0 means no hard failure detected, including cases with review notes. Exit 1 identifies a detected error. Exit 2 indicates usage, input or contract failure.

**Optional token counts.** Add `--o200k` to context in a Python environment with tiktoken and its standard pre-cached o200k_base vocabulary. The tool checks for a known local vocabulary before requesting the encoding. If unavailable, use the default word and character counts. This measures selected text only, not the actual session, tool overhead, multimodal input or other model tokenizers.

## Study this package

From a trusted package, use [study.py](study.py). The reader uses `he.json` and checks the installed inventory, including module completeness and new unlisted package files. Engineering study includes installed examples, domains, intelligence, templates, procedures and tools. It excludes `evaluations/` and `docs/genesis.md`. A coordinator can remove those two targets together from a teaching copy. Partial omissions fail. Maintainer study requires both. The changelog and active decisions remain in both editions. A teaching copy with those files physically removed supports engineering study only. Links to withheld pages and full-package validation require the original installation. A filtered display does not restrict access to a complete checkout. The map reports absent modules and exclusions. An edition is identified by its version, selected source hashes, mode and installed modules. This detects changes since acknowledgment. Verify the initial installation against a trusted source separately.

```sh
python3 -I tools/study.py map
python3 -I tools/study.py next --reader first-build
python3 -I tools/study.py ack END_CODE --reader first-build
python3 -I tools/study.py status --reader first-build
```

Replace `first-build` with a fresh ID for each reader and edition. Use 1–64 ASCII letters, digits, hyphens or underscores, starting with a letter or digit. Give each ID one writer. For the larger edition add `--mode maintainer` to every command.

Read each `next` section in full. Repeat `next` if interrupted before the end. After reading, replace `END_CODE` with the printed code. Only `ack` writes, under `local/reading/`. Alternate `next` and `ack` until status reports completion. After an interruption check `status` with the same ID before continuing. If a source or receipt no longer matches, preserve the record and reconcile changes before starting a new ID. See [manual study](../core/rehydration.md) for read-only media.

Keep private files out of the manifest. Only declared files are read for study. Ignore local private storage, Git metadata, the local virtual environment, caches and .DS_Store. A developer checkout with extra files may require an isolated package copy. Keep a record of any missing parts. The reader does not open optional material outside this installation.

## Make a new workspace or note

```sh
python3 -I tools/he.py new ../menu-study --shape note --title 'Menu comparison' \
  --goal 'Compare price readability in two mobile samples.' \
  --boundary 'Local previews only. Do not publish.' \
  --check 'Inspect the final digit at 360 pixels.'
```

This previews a single `BRIEF.md`. For a continuing workspace, preview the default below.

```sh
python3 -I tools/he.py new ../studio --shape workspace --title Studio \
  --goal 'Track poster revisions.' --boundary 'Keep drafts local.' \
  --check 'Recover the last approved revision.'
```

Choose an authorized new location outside this package. Add `--create` to write the preview. Add `--no-archival` for a workspace that should omit the toolkit. Choose this explicitly when the [build criteria](../workflows/build.md#new-workspaces) apply. The command does not interpret free-form project boundaries. Existing destinations are refused. If interrupted during writing, inspect partial output before retrying.

The workspace includes one shared entry, Claude and Gemini pointers, a current record and a manifest. The default also copies the nine [toolkit files](../conversation-archival/SKILL.md) declared under `conversation-archival/` in the package manifest and the package license as `conversation-archival/LICENSE`. Only the named distribution files travel. No conversation, registry, account setting or native installation is copied. The ordinary start route skips the toolkit. A private save can use `local/conversations/<thread-id>/`, excluded by the generated `.gitignore`. Git exclusions do not control cloud sync or local access. Use a private location outside shared storage when needed.

For a custom build, take these same files from a clean starter, link the skill from the project's own manual and merge the ignore rule without replacing existing rules. If using `he.json`, retain the archive route, required paths and checksum record. The validator compares the toolkit with its recorded hashes. To refresh, compare a fresh starter with the installed copy, preserve local changes, then replace only the approved files and their receipt. Test a fictional save and source check from the target alone. There is no background update.

New workspaces use the same two files for start and resume, even with `--no-archival`. They explain when to update a checkpoint and how to verify the next move after an interruption. Validation checks that each declared route has a nonempty check. The starter tests separately require a resume route in new workspaces. Existing start-only manifests remain supported.

## Private inspection boundaries

Start at the workspace root. All inspection commands, including direct context reads, exclude `local/` and `history/conversations/` at any depth by default. They also skip the categories below. A custom private directory can be declared in the top-level `he.json` before storing anything there. For example, add this field to the existing object.

~~~json
{"private_roots": ["notes/interviews", "records/unpublished"]}
~~~

Use a list of plain relative directories separated by forward slashes. Avoid absolute paths, dot components, patterns, links, duplicate or overlapping roots, and built-in exclusions. Comparisons ignore case and normalize Unicode. Public entries, required files, optional module files and reading routes cannot be hidden by the declaration. Keep the manifest itself public. A malformed or ambiguous declaration stops inspection before the Markdown scan. Use the exact spelling `private_roots`. Test the exclusion with a fictional file before adding private material. Without a declaration, only built-in and applicable enclosing exclusions protect a custom path. Child manifests can narrow a scan or direct lookup from the selected root. Selecting a subdirectory as the root bypasses declarations above it, so always select the owning root.

**Migrating public material.** If a previous route used a public page under a reserved directory, keep the private history in place. With authorization, put only the reviewed public material in an ordinary location, update its links and manifest together, and verify both the public route and the private exclusion. If unsure, hold inspection and ask the owner to identify the public copy.

The inspector does not implement Git ignore rules. An ignore pattern alone cannot keep custom material out of inspection. Conversely, a private root does not prevent a Git add, cloud sync or other program from reading it. The bundle check only looks for the starter's literal ignore rule. Check the actual destination separately with the repository's effective ignore rules and tracked files, and inspect the intended distribution. Retain the exclusion while private data remains, even after capture stops. For shared folders prefer an approved private location outside the tree.

## Scope and limitations

The [package manifest](../he.json) defines required files and optional modules. Each optional directory has its own entry and file list. A module may be omitted as a whole. If installed, its entry and required files must live inside its directory. Put shared requirements in the top-level list. The example module, if present, contains a miniature with its own manifest. Each route begins at the declared entry. Its read list is an estimate of the starting path. It cannot observe a model’s context. A Markdown destination has to be reachable from the entry somewhere in the supported link graph. Route ordering, factual validity and the meaning of the acceptance check need human or agent review.

The scanner excludes symlinks, nested repositories, most dot directories, common archives, private, raw, dependency and generated folders. It can inspect Markdown inside .agents, .claude, .codex and .gemini. Files over 4 MiB, binary inputs and invalid UTF-8 are skipped with a note or rejected on explicit reads. The local, transcripts and results directories are also excluded. These filters are conveniences, not an access-control boundary. Do not aim it at mixed roots or confidential stores. Excluded or external links are not evidence of a verified target.

The parser does not implement all Markdown, images, arbitrary HTML, wiki syntax, YAML, references embedded in prose or every application’s import rules. Check those separately. A zero count can mean no applicable files. Treat unusually small inventories as a question about scope.

## Create a conversation archive

Use the [portable archival instructions](../conversation-archival/SKILL.md). The toolkit generates the transcript and receipts, compares against the selected source and supports persistent, tested data mappings. For a fork, use the toolkit verifier for the full history including inherited items. The standalone verifier below checks local parts only and needs at least one part.

## Check a conversation archive

Use [the capture verifier](verify_capture.py) on a trusted, locally selected pair of files. Run `python3 -I tools/verify_capture.py /path/to/transcript.md /path/to/verification.json`. It reads the transcript, receipt and listed local attachments. No export, upload or rewrite occurs.

The receipt contains `transcript_sha256` for the complete UTF-8 file, a `messages` array in order and an optional `assets` object mapping relative filenames to SHA-256. Each message records its one-based `message` number, `role`, inclusive `start` and exclusive `end` byte offsets of its body in the transcript and a `sha256` of the original body. Verify against the source when constructing the receipt. A matching receipt can detect accidental changes. It cannot detect an incomplete original export, certify the speaker or authenticate a receipt rewritten alongside the transcript.

## Verify a continued archive

Run `python3 -I tools/verify_capture.py --chain /path/to/chain.json`. A JSON object with an ordered `parts` array identifies each folder, one-based inclusive start and end message numbers and the transcript sha256. Paths are relative to the index. Each folder contains transcript.md and verification.json. The original can be an existing standalone receipt. For new captures include `thread_id` on the receipt and `source_id` on each message. Use nonempty strings without surrounding whitespace. The first part may omit global numbering. If supplied, those numbers must also match the chain.

Every continuation also records previous_transcript_sha256, the last preserved message ID as anchor_source_id, and a global_message number per message. The local message field still starts at one per segment. Verify the anchor against the actual source, including the text when a legacy receipt lacks source IDs. The verifier checks linked bytes, continuity and available IDs. It cannot establish completeness of a provider's history or detect a branch substitution that left all recorded evidence intact.

## Deferred campaign overview

The [overview generator](reviews.py) reads a selected private campaign directory. It never traverses the projects under review. Run `python3 -I tools/reviews.py PATH` to preview the Markdown. Save successful output to overview.md in that campaign. Run the same command with `--check` to compare the saved index with current records. Exit 1 means a stale overview or incomplete review record. Exit 2 means invalid input. Re-render to a temporary file and inspect before replacing an existing overview.

For each target use `assessments/<lowercase-slug>/` with audit.md, contributions.md and implementation.md. Keep one review.json in that folder. A reviewer records a short title, integer order, next (a trigger), disposition (deferred, historical, paused, in progress, implemented, verified or declined) and sha256 (a map from filenames to their accepted SHA-256 digests). Include all three reports. Use plain labels without links or markup. Approved report edits require fresh human or coordinator review before refreshing hashes. For an implemented or verified disposition, also include `outcome.md` documenting the current decision and evidence, with its own digest under `sha256`. Review older outcomes against the actual work before adding that digest. A missing or changed digest keeps the status under review.

The tool flags missing records, changed content or absent hashes. It does not infer verification from a file’s presence. Reconcile the target independently at use time. Keep private paths, project details and generated pages outside the shared package.
