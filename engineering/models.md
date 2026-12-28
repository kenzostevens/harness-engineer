# Adapt help to the job

Separate three variables before rewriting a prompt. Which model is reasoning? Which application decides what it can see and do? What evidence and authority does this task require? An assistant that received no instructions has a different problem from one that received incompatible rules.

## Choose the amount of help

| Observable condition | Start with | If it fails |
|---|---|---|
| Open problem, clear acceptance test | Goal, context, permitted actions, protected behavior and proof | Supply a counterexample or missing source. |
| Repeated work with frequent omissions | Named inputs, short checklist and example of a correct output | Convert the checkable part to a tool. |
| Limited reasoning or small context | One task packet, a few allowed actions, one expected output and explicit stop states | Narrow its role to preparation. Escalate missing judgments. |
| High consequence, any model | Keep permissions, ceilings, validation and receipts outside discretion | Block the side effect. Hand back the evidence. |

Never let more confidence, a larger context window or extra effort increase authority. A model can be reliable on a constrained subtask while remaining unsuitable for the end-to-end job.

## Same task at two levels

**Open assignment.** “Find why some old samples reopen in the wrong colour. Preserve approved colours, reproduce one failing link, fix the cause locally and compare the old and current samples. Do not publish.” The agent may choose inspection methods.

**Constrained assignment.** Supply the two fixture IDs and their approved values, a read-only rendering command and the three outcomes PASS, DIFFERENT and UNAVAILABLE. Ask for observed pairs beside expected pairs. A difference or missing render goes to a maintainer with the exact ID. The smaller executor can establish a regression without being asked to redesign the colour engine.

## Application differences

Determine the actual starting folder, instruction discovery path, supported skill locations, available data and tool permissions. Keep business decisions in one project-owned source. Add a thin pointer for an application that requires a different entrance. Do not rely on an agent launched at a parent to discover every nested manual or on a child repository to inherit the parent’s law.

Keep release-specific advice in the optional intelligence library. When it is absent, establish the task contract and the available tools, use the smallest authorized reversible step, and verify its result before expanding discretion. If a workaround is justified, name the app, observed failure, smallest exception, date and a retest condition. Reconsider when the model, task or app changes. Avoid permanent job titles based on a model’s brand.

## Record two roles

The builder designs the procedure. The executor runs it. Independently list each role’s model, application, available context, tools and permissions, or mark unknown. A strong builder may leave a weaker executor a state table and a validation command. A weaker builder may prepare evidence without approving a foundational change. A shared method can have thin client adapters while preserving one source for business rules. If no model is named, write for capability requirements instead of guessing a provider.
