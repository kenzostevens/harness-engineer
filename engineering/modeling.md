# Model the decisions that can change

A domain model describes the things people distinguish and the rules connecting them. Start from the decision a person needs to make. A single word like “active” can hide several independent questions.

## Follow a change all the way through

A language school asks who should attend Tuesday's workshops. A person belongs to a cohort and signs up for individual sessions. A switch to remote attendance for one session should change the room count and the online host's list. It leaves the rest of the cohort and the person's other sessions alone. The person, the cohort, the session and the person's participation in that session have different identities. A preference on the person or a flag on the session has the wrong scope.

An effective date says when a change applies. A recording date says when the school learned about it. Actual attendance is a third fact. A retrospective correction of the register need not change tomorrow's expected attendance.

| Design | Consequence |
|---|---|
| One mode per person | The exception silently follows the person into every workshop. |
| Copy the cohort default into every signup | A change of default cannot distinguish a deliberate choice from an inherited value. This is right only if those values were fixed at signup. |
| Record an explicit choice on the individual signup | A new default can flow through to uncommitted signups. A withdrawal can remove just that choice. Preserve an accepted term explicitly when it must outlive the default. |
| General rules service for all possible exceptions | Another system to maintain. It may earn its cost when several schools actually share complex policies. |

To check inheritance, change a cohort default to remote. A participant who explicitly fixed in-person attendance should stay in person while a neighbor using the old default moves online. They looked identical before this change.

Try switching a participant directly from one class to another, then clearing the class and choosing again. During the gap, the timetable might show a suggested room. Check whether the final signup silently kept that suggestion as a confirmed booking. Test what a new reader sees after reopening the record.

In a separate case, suppose Ana and Bo normally attend in person. Ana joins remotely for Tuesday only. Bo then cancels. Tuesday has zero people in the room and one online. If Ana withdraws her remote request, Tuesday has one in the room and none online. Bo stays cancelled. An unchanged Wednesday list provides a control. These few observations can test a handwritten roster as well as a program.

## Where a model fails in practice

The data can represent a change that the operator cannot make. A form might let the operator name Ana but apply the new mode to her entire course. A correctly filed note might be invisible to the room list. A preview and its export might share the same stale calculation. Look for the first point at which the real distinction disappears, from evidence to permitted action to storage to the consumer's result. Test that point against a small independently worked expectation.

Some facts must change together. A seat exchange may require both participants and a single capacity check. If a message says “swap the Tuesday pair” and two pairs fit, retain the ambiguity. Inventing finer detail can make the record worse. When one person needs a one-time headcount, an annotated list may settle the whole job.

See [authority](access.md) for who may record a decision, [state](state.md) for history and [effects](../patterns/effects.md) for changes across systems.
