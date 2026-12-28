# How the parts fit

Read the [entry](../AGENTS.md) for a task. The first read should answer what kind of job this is and which source to open. Ordinary use starts with the relevant procedure. For a requested [complete study](rehydration.md), follow the selected edition.

| Layer | Responsibility | Dependency rule |
|---|---|---|
| Core | [Principles](principles.md), [terminology](terminology.md), [method](method.md) and collaboration | Works without a personal profile, provider or example. |
| Engineering | [Nineteen disciplines](../engineering/README.md) and reusable patterns | Explain why a mechanism exists, when to omit it and how to check it. |
| Procedures | Portable skills routed from the entry | Invoke tools where useful. State their limitations if unavailable. |
| Tools | Local inspection, checks and explicit generation | Read no application secrets. Never execute target code as part of inspection. |
| Intelligence | Optional dated findings in `intelligence/` | Keep model and runtime release claims here. Core methods must work when this entire folder is absent. |
| Domains | Optional guidance in `domains/` | Consult when relevant. Unavailable local evidence stays unknown. |
| Examples | Optional fictional designs in `examples/` | Teach by illustration. No operating instruction depends on them. |
| Maintenance | Current state, decisions, [evaluation](../evaluations/README.md) and [release procedure](../docs/release.md) | Distinguish past evidence from permission to act today. |

## Interface between workspaces

When two projects share an artifact, define its owner, stable address, format, accepted revisions, who may read it, and the behavior if it is missing. A second job can consume the same voice reference without acquiring the first job’s customer list or permissions. A record of the exact message someone sent stays fixed even if the live voice guide changes.

Use a link for a current shared dependency. Capture an attributed snapshot when a portable deliverable or historical proof requires it and copying is allowed. Store a generated copy only when a consumer cannot use the source directly. Give it a rebuild check. Before moving a provider, test one known consumer and identify any callers outside the search scope.
