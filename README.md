# Harness Engineer

Build a workspace an AI agent can use again tomorrow. Give a file-reading agent one real task and this folder. It can design the instructions, tools, records and checks that let a new conversation pick up where the last one stopped.

**Version 1.1.1** · Loop Engineering. See [changes](CHANGELOG.md) and [verification limits](evaluations/review.md).

**[Try a first project](GETTING-STARTED.md)** · [Choose a workflow](AGENTS.md) · [Study the method](core/rehydration.md) · [Check this edition](evaluations/review.md)

## Start here

Download the repository or clone it with Git.

```sh
git clone https://github.com/kenzostevens/harness-engineer.git
cd harness-engineer
```

Open the folder in an agent that can read local files. Paste this, substituting your own work if you like.

> Read AGENTS.md. I manage design revisions for several clients. Sometimes I lose track of which version a client saw and which changes they approved. Show me how a new chat could tell the difference. Discuss the design before changing files.

For a guided example with fictional data, start at [step 1](GETTING-STARTED.md#1-start-in-harness-engineer) or [step 2](GETTING-STARTED.md#2-ask-for-something-you-can-use) if you already have a design.

For client work, a useful answer might suggest keeping a dated copy of what each client saw and a separate pointer to the current draft. If you only have two drafts to compare today, a note may suffice. Ask the agent to build when you want it to write files. Give the new project its own location outside this folder.

A **harness** is what surrounds a model as it works, including its instructions, available evidence, tools, permissions and memory. Harness Engineer helps you build or improve that environment. The resulting project owns its work and can run independently.

## Choose the job

| You want to… | Ask the agent |
|---|---|
| [Start from an idea](workflows/discover.md) | “I keep repeating this task. Help me decide what’s worth saving.” |
| [Build a workspace](workflows/build.md) | “Create a local project for tracking revisions. Show me how to resume it. Never send anything.” |
| [Inspect an existing system](workflows/audit.md) | “Trace why this report says complete when a result is missing. Findings only.” |
| [Apply a repair](workflows/upgrade.md) | “Fix the approved issue. Reproduce it first and show that the other outputs still work.” |
| [Conversation Archival](workflows/archive.md) | “Save this conversation.” |
| [Change the operating model](workflows/adapt.md) | “Design the part a smaller model can reliably handle. Show where it should stop.” |

The [shared manual](AGENTS.md) routes 17 workflows. A two-way review can also identify what the project teaches the method. A recommendation is advisory until implementation is requested.

**Working through an open question.** Ask “How would this project decide what to investigate next, or when to stop?” [Loop engineering](engineering/orchestration.md#loop-engineering) shows how to challenge an apparent answer and preserve a useful result when the goal changes.

**Returning after a break.** Ask “Where did we stop? Just check.” New workspaces keep their current position in a short record. A returning agent checks the actual revision, outstanding effects and scope before resuming. It can use the project without the original chat. See [how a return works](patterns/continuity.md#return-after-an-interruption) and [when to retire a workaround](engineering/lifecycle.md#test-removal).

New workspaces include Conversation Archival by default. Capture runs on request unless the owner explicitly chooses [project milestone saves](workflows/archive.md#saving-at-project-milestones). The toolkit remains usable after moving the workspace. Single notes stay lean. See [starter options](tools/README.md#make-a-new-workspace-or-note) for `--no-archival`.

**Saving a chat.** Ask “Can you save this conversation?” The [included skill](conversation-archival/SKILL.md) can extract and verify a local Claude Code or Codex session when the host exposes its ID and transcript. No separate skill installation is required. From this folder you can also run `python3 -I conversation-archival/archive.py save current --out DEST` with a private destination outside the package. Substitute an authorized export path for `current` when needed.

A new user can start with the built-in readers. For another provider, [test a mapping](conversation-archival/adapters.md) against an independent example. Registration saves a reusable adapter and its own skill instructions in a private registry. Complex sources can require a converter.

## How much does the agent need to read?

For everyday work, start with one job. For a major design, you can ask for the complete engineering edition before construction. A maintainer can additionally study the history, evaluations and tests. [Reading routes and recovery](core/rehydration.md) explain how to resume a long read.

| Route | Approximate text tokens |
|---|---:|
| Shared entry | 700 |
| Entry plus one workflow | 1,000–1,950 |
| Deep orientation (legacy `full`) | 11,000 |
| Complete engineering study | 84,000 |
| Complete maintainer study | 114,000 |

Rounded estimates for the complete installation using `o200k_base`. The totals are alternatives. A model’s tokenizer, host instructions, tools, conversation and your project files affect actual usage.

## Use it with your tools

The method is Markdown. No global installation, provider account or plugin is required by this package. Your agent needs access to the files you want it to use. [Claude](CLAUDE.md) and [Gemini](GEMINI.md) have pointers to the same manual. If automatic discovery fails, give the agent the path to `AGENTS.md`. See [discovery options](docs/discovery.md).

Keep [personal preferences](docs/local.md) under `local/` and out of shared copies. When copying the distribution, include the hidden `.gitignore`. The optional folders `examples/`, `domains/`, `intelligence/` and `intelligence/models/` can each be removed as a whole.

With Python 3.9 or later, these local checks work from the package root.

```sh
python3 -I tools/he.py validate .
python3 -I tools/study.py map
```

The first checks the package structure. The second lists the installed engineering edition. Neither starts a model or a project. For a teaching copy that deliberately withholds `evaluations/` and `docs/genesis.md`, use only the second command. See [tool reference](tools/README.md) and [release checks](docs/release.md).

## Explore

* [Method](core/method.md) · [Principles](core/principles.md) · [Terms](core/terminology.md) · [Architecture](core/architecture.md)
* [19 disciplines](engineering/README.md) · [Portable skills](engineering/skills.md) · [Templates](templates/README.md) · [Evidence](research/coverage.md)
* [Project state](state/NOW.md) · [Decisions](state/DECISIONS.md) · [Origins](docs/genesis.md) · [Evaluations](evaluations/README.md) · [Changelog](CHANGELOG.md) · [Version](VERSION)

## License

[MIT License](LICENSE) · Copyright (c) 2026 kenzostevens
