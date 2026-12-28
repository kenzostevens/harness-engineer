# Choose the unit before naming folders

Find the thing a person counts, resumes or hands to someone else. In a service business it may be a client, in a shift a conversation, in a data operation a committed run. A person, an interaction and a batch may all exist in one system and require different owners.

## Select the shape

| If the useful unit is… | Start with… | Failure that earns more structure |
|---|---|---|
| One question or temporary comparison | A note with the alternatives, observations and the decision | Somebody must reproduce the result or keep editing it. |
| An ordered transformation | A sequence of input, transformation, output and check | An expensive step cannot be repeated or two parties hand work across a boundary. |
| A client, application or session | A record template and an index over records | A question cannot be answered without searching every folder. |
| A body of evidence | Source records, claims and pages compiled from them | Competing versions or missing provenance change the answer. |
| A network of roles and dependencies | A map of who produces, consumes and owns each changing fact | Changes surprise an external consumer. |
| A product under maintenance | A map of the important objects, actions and affected tests | A change looks right locally and breaks old artifacts elsewhere. |

A real business often nests several shapes. A client record may contain a launch sequence and consume the same pricing policy as many other records. Store the policy once. Capture the version the client actually accepted inside their historical record. A later price change cannot rewrite that history.

A container and its contents can have different rules. [Domain modeling](modeling.md) follows one change from a real decision through the records and results that depend on it.

## Draw boundaries where mistakes occur

Use one concrete route. A new meeting produces a recording, then a checked transcript, then a decision about what should change. A one-person job can keep those steps in a single procedure. Separate them when different people own the handoff, a step needs retry or the evidence needs a different retention policy. Number folders only when that order matters.

Keep a stable entrance and put detailed instructions beside the material they govern. For a dependency map, connect the owner, its consumers and the check that will reveal a broken relationship. Distinguish a link mentioned in notes from an operational dependency. Identify any outside consumer you could not verify.

## Does a separate folder help?

Separate files where ownership, access, recovery or expected scale differs. An empty container that adds another stop on every read needs a reason. If a new reader might miss the starting point, a precise pointer often solves the issue. Preserve existing filenames that real workflows already rely on. A tidy diagram is a weak reason to move them.
