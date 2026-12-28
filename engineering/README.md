# Nineteen engineering disciplines

For focused work, start with the question closest to the job. Use as many disciplines as the decision warrants.

| Area | Question | Discipline |
|---|---|---|
| Design | What did the operator actually commission? | 01 [Requirements engineering](requirements.md) |
| Design | How does a reader locate the authority? | 02 [Information architecture](structure.md) |
| Design | Who should reason, execute and integrate? | 03 [Agent architecture](coordination.md) |
| Design | What deserves a human interruption? | 04 [Human factors](human-factors.md) |
| Intelligence | How should the request be expressed? | 05 [Prompt engineering](instructions.md) |
| Intelligence | Which sources matter now? | 06 [Context engineering](context.md) |
| Intelligence | Which claims can we reuse? | 07 [Knowledge engineering](knowledge.md) |
| Intelligence | Where can the next session resume? | 08 [Memory and state](state.md) |
| Intelligence | How much help does this executor need? | 09 [Model adaptation](models.md) |
| Execution | Which action belongs in code? | 10 [Tool engineering](capabilities.md) |
| Execution | When should the procedure activate? | 11 [Skill engineering](skills.md) |
| Execution | What depends on what, and where can work stop? | 12 [Workflow orchestration](orchestration.md) |
| Assurance | How could the claimed improvement be wrong? | 13 [Evaluation engineering](verification.md) |
| Assurance | What happens after a timeout or partial write? | 14 [Reliability engineering](reliability.md) |
| Assurance | How can an outsider diagnose a stall? | 15 [Observability](observability.md) |
| Assurance | Who may act on which target? | 16 [Access control](access.md) |
| Assurance | What material or dependency could cause harm? | 17 [Security engineering](security.md) |
| Operations | Is the improvement worth maintaining? | 18 [Performance and cost](performance.md) |
| Operations | What changes when the mission ends? | 19 [Lifecycle management](lifecycle.md) |

## Reusable patterns

Start with [continuity](../patterns/continuity.md) when the work outlives a session. Add [approval control](../patterns/approval.md) for protected wording or artifacts, [run records](../patterns/runs.md) for consequential operations, and [operator limits](../patterns/operator.md) for narrow execution. See the [templates](../templates/README.md) and [tools](../tools/README.md) for implementation aids. The optional examples directory provides illustrations only.

## When creating a capability

[Domain modeling](modeling.md) shows how to locate independent changes and test their consequences. [Creative exploration](../patterns/exploration.md) shows how to discover a preference through the work. Use them across disciplines where the decision warrants it.

## When the subject is an existing practice

[Knowledge elicitation](elicitation.md) turns a practitioner's choice into evidence. [Transfer assessment](transfer.md) tests what another project could use. These apply across the nineteen disciplines. Neither requires a preinstalled domain library.
