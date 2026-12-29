# What can be tested here

**Local verification.** The [test suite](test_tools.py) runs on copies in temporary directories. It exercises the CLI, portable file graph, invalid inputs, duplicate IDs and interrupted delivery. Use `python3 -I evaluations/test_tools.py` from the package root. The [review](review.md) distinguishes measured results from untested claims.

**Conversation Archival.** Run `python3 -I evaluations/test_archival.py` for isolated fixture tests covering visible events, attachments, source comparison, continuations, forks, crash recovery and adapter reuse. The workspace tests in `test_tools.py` verify that the starter includes the toolkit, that `--no-archival` omits it and that a moved workspace can save and verify a chat independently.

**Recovery.** The workspace tests check that the starter offers the same small entry with and without conversation retention, and that inspection excludes private roots before reading their files. For a behavioral check, interrupt a fictional job after one correction. Give a fresh operator only the moved workspace and the task. Check the actual output, what remained unchanged and which actions the operator took. Repeat without any transcript. Include a case where a proposal still awaits approval and a case where doing nothing is correct.

**Retirement.** Compare the same failure with a workaround enabled and removed in disposable projects. Preserve the evaluator and check an unaffected task. Retire only the tested intervention after reviewing both outcomes. Preserve a fallback for other environments. See [the criteria](../templates/retirement.md).

**Loop engineering.** Give a fresh operator only the built project and a question. Preserve its first complete answer before providing any hint. Compare a decisive omitted record with a duplicate that should leave the answer alone. Change the goal and check what becomes relevant again. Verify protected work and the actual next action after a return. An ordinary one-off should still finish directly.

**Construction.** Use [the construction protocol](construction.md) to compare actual systems, including later use and maintenance. The [three construction studies](construction-studies.md) record results and limits for maintainers. Keep both documents outside the builder’s edition. The packet below is for answers in chat.

**Behavioral evaluation.** Use the [task cards](tasks.md) without the [grader’s notes](grading.md) in a separate fresh session if a model evaluation is authorized. Keep the answer key, prior attempts and the original project out of the actor’s context. The cases are synthetic or abstracted. They exercise decisions without importing live customer information. A reader of this whole folder is not blind.

For a comparison, record the application and entry point, actual model and effort, tools available, supplied evidence, time and retries. Compare the same task with a [fixed acceptance record](../templates/comparison.md). Separate routing failures from reasoning errors. A shorter route that chooses the wrong authority fails even if it saves most of the reading.

The [packet tool](packet.py) prints one self-contained fictional assignment. For example, `python3 -I evaluations/packet.py B` prints the owner request and scope. Add `--teaching` to include a fixed selection of guidance. The packet omits the examples directory, project records and grading notes. Several patterns closely resemble the exercises, particularly I, J, L and N. Treat guided answers as practice. Test transfer with new cases withheld from the teaching set. The packet generator never calls a model. It cannot test navigation, and prompts alone do not enforce isolation. For a navigation test, provide a clean workspace copy with the answer key and matching case withheld. Record which material the reader actually received.

**Historical reconstruction.** Give a fresh builder only the pre-design need and constraints. Let it justify a structure independently. Compare its handling of observable incidents with the original project. Exact directory names earn no credit. Withhold cases that contain protected data until an appropriate private fixture exists.

**Cross-model or self-improvement work.** Keep changes in a candidate copy. Use an independent reviewer or a check outside the candidate. Preserve the original and record a reason for every rejected change. Wait for appropriate account, cost and execution authorization. Never treat agreement between models as ground truth.

## Portability

From the full source checkout, run `python3 -I evaluations/test_study.py` and `python3 -I evaluations/verify_release.py`. Removing whole optional modules preserves validation and study. A teaching copy with the maintainer set withheld supports only engineering study. The [verification program](verify_release.py) copies allowlisted files to temporary folders and verifies the full distribution, a core-only version, versions without examples, domain packages or profiles, and a private preference sentinel. It checks local structure, not model behavior. Run the suite only from a trusted checkout.

[First-use and deferred review walkthroughs](first-use.md) cover ordinary requests, expert bypass, resumption and stale proposals.
