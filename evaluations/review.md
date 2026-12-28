# Release review · 1.0.0

The main branch extends the archival workflow from the original 1.0.0 tag. The [fixture tests](test_archival.py) cover preservation, interruption and adapter reuse. Results apply to the tested formats. No general compatibility claim extends to every client or model.

This update retains the 19 engineering disciplines and 17 portable workflows. The archival workflow also links one self-contained skill package. The [MIT License](../LICENSE) is included in both study editions.

## Archival checks and limits

The source comparison used independent ordered message digests from existing private captures. The initial tests exposed two gaps. An asynchronous reply can be recorded as a delivery event only, and a fork can point directly to an earlier ancestor. The adapter now handles both. All 19 selected thread views matched their expected body hashes and phases through the recorded cutoffs. This covers 635 distinct visible items with shared history counted once. A referenced paste required separate file bytes. Ten local Claude Code JSONL records were also tested in ZIP containers. Exact-session lookup was also checked using those recorded Claude Code IDs and local files. These tests did not launch a live Claude client.

An isolated first save of 1,200 synthetic messages produced a 67-token JSON result and the repeat returned 66 tokens, measured with o200k_base. The rendered transcript measured about 755,000 tokens. These are text counts. They exclude prior instructions, tool overhead and reasoning. Both runs still process source bytes locally. No cross-model billing or latency claim follows.

## Workspace generation

A new workspace includes the archival procedure unless excluded. The [starter tests](test_tools.py) move a generated workspace, remove its disposable builder and use the local toolkit to save, extend and verify a fictional conversation. They also exercise the opt-out, single-note behavior, tampering, incomplete sources and private-file exclusion. [Installation checks](verify_release.py) generate and validate a workspace from every supported package variant.

## Release checks

The full installation includes 145 files. Engineering study covers 132. Removing the optional examples, domains and intelligence leaves 115 maintainer files and 102 engineering files. The two editions share the same working manual. Only maintainers receive the evaluation files and origin narrative during study.

A first-use reviewer walked the fictional poster exercise in a disposable project. A read-only return preserved the file and an authorized correction changed just the day. That return was simulated within one session. The earlier development release also had a separate reader check a moved project without this library.

## Reproduce the checks

| Check | What it covers | Limit |
|---|---|---|
| [Workspace tests](test_tools.py) | Local inspection, invalid inputs, optional modules, generation, capture chains, deferred reports, reasoning packets and dispatch recovery | Local fixtures cannot establish a live transfer or authenticate an account. |
| [Reader tests](test_study.py) | Source reconstruction, separate readers, interruption, changed files, private exclusions and version agreement | Acknowledgments record progress. They cannot certify understanding. |
| [Package checks](verify_release.py) | Complete and core-only installations, plus copies without examples, model profiles, intelligence or domains. Direct workflow routes and study inventories are checked against actual copies. | Link checks cover supported local Markdown syntax. Filenames alone cannot establish which revision is current. |
| [First use](first-use.md) | Return to a new project with the engineering library absent and make a scoped correction. | No claim about automatic discovery in every application. |

Follow [the release procedure](../docs/release.md) from a trusted checkout. External links, native Windows operation, cross-model performance and long-term user outcomes are outside these checks.

## What informed this release

The [construction studies](construction-studies.md) used fictional assignments with one model family. The last comparison was inconclusive against both baselines. It tested a proposal for the earlier development edition. It did not measure the stable release.

Two subsequent maintenance projects used the method. In one, local fixtures exposed an unsafe replacement sequence and ambiguous cleanup receipts. In another, a direct replacement worked while clearing the old selection before typing the new one introduced an unwanted default. Both projects received local fixes and regression checks. The operational services and physical devices were outside those checks. These observations informed the examples on approval, verification and recovery. They cannot isolate the effect of reading a particular guide.

The package includes fictional examples and aggregate observations. All source conversations, private field records, raw trial submissions and private coordination records remain outside the distribution.
