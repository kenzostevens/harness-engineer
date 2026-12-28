# How Harness Engineer began

One project could take a new assistant hours to understand. Its history explained every decision behind the original design. Yet the list of required reading omitted a short, newer document that changed which version the operator should use that day.

That gap shaped Harness Engineer. The original plan was to improve a workspace template. The more useful question was **what does an agent need to make the right decision when the person who set everything up is absent?**

## The first useful distinction

Consider two people asking about the same project. One needs to know which draft to use this morning. The other wants to redesign the process that produces every draft.

The first needs the current versions, a way to choose between them and a warning about any unresolved edits. The second may need the original brief, rejected alternatives and the failures that earned each safeguard. Requiring both people to reconstruct the same history wastes the first person’s time. Giving both a short status summary strips the second person of the context needed to make a good change.

That is why [context restoration](../core/rehydration.md) is a deliberate option. The method separates orientation, a focused task, recovery after an interruption and deep study.

## What survived the prototypes

**Teach through a real task.** A first-time operator can ask for help keeping track of a missed follow-up. Once the agent shows how a new session finds the last confirmed action, the word *checkpoint* has a concrete meaning. An experienced operator can go straight to the [engineering reference](../engineering/README.md).

**Keep the method portable.** A procedure can begin as a Markdown file reached through a short, recognizable request. The application may provide a native shortcut later. The procedure still has one owner. A resulting workspace should be able to handle ordinary work after the engineering library is removed.

**Distinguish the requirement from the workaround.** A transcription procedure had grown as people tried to correct speaker attribution. Keeping the original language and marking uncertain speakers were lasting requirements. Whether a new model still needed all the coaching was an unanswered question. Preserve the difficult exchange as a test before removing the instructions.

**Let the project teach the engineer.** During the first portfolio review, investigators returned two separate judgments. What would improve the project? What could another project learn from it? A repair could be urgent for one operator and still add nothing to the shared method. That became the basis for [contribution assessment](../workflows/contribute.md).

## A lesson from reviewing working systems

An operation could finish successfully, write a result and still fall short of the promise a person relied on. A preview could report delivery despite sending nothing. A backup could match the captured files even though the working folder had changed during upload. A release could be live despite a failed final check.

The common question was **which result, at which destination, for which revision, does the evidence actually establish?** We kept that question and several [failure cases](../patterns/effects.md). The original projects retained their own permissions and procedures. Their owners could revisit [deferred recommendations](../workflows/handoff.md) when the timing made sense.

## Why the history has two forms

The conversation behind this project grew long enough that even the process of preserving it needed a recovery plan. A private transcript keeps the original words and corrections. A checkpoint tells a returning agent where to resume. This public account explains the decisions without requiring the reader to know the people, clients or source projects involved.

The [decision records](../state/DECISIONS.md) explain the current design. The [changelog](../CHANGELOG.md) identifies what shipped. Neither proves how well the method works for someone new.

## The question still open

Does a capable agent that studies Harness Engineer build a better workspace than the same agent working independently?

Three [construction studies](../evaluations/construction-studies.md) gave fresh builders unfamiliar assignments, then handed the results to operators who had never seen the design conversation. A later assistant could sometimes explain the right answer while the saved system still produced the wrong one. That changed how we evaluate a workspace. We now examine its ordinary output before a maintainer makes repairs. The broader question remains open.
