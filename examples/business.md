# A call answering service from first dial to renewal

A small company sells after-hours answering to workshops. Its product is built. The owner wants to turn qualified conversations into trials and prove what the service delivered. A simulator exists and should remain useful without contaminating customer evidence.

## Design the authorities first

| Question | Owner | What cannot substitute |
|---|---|---|
| Which prospect needs follow-up? | CRM disposition and timestamp | A block summary |
| What may I say? | Approved script and channel-specific offer record | A persuasive draft or public headline |
| Which objections recur? | Real call IDs and reviewed passages | Rehearsals or two transcripts of one call |
| What has this shop accepted? | Dated customer agreement and trial record | Today’s standard price |
| What was recovered? | Matched service evidence and customer confirmation | A missed call or a booking alone |
| What was paid? | Payment receipt | A successful trial or invoice issued |

## Build only what earns its place

```text
answering/
  AGENTS.md
  current.md
  decisions.md
  rules/offer.md
  rules/script.md
  operations/block.md
  operations/review.md
  customers/_template/launch.md
  evidence/calls/
  evidence/claims/
  practice/
```

Start with the current state and the route for this job. Open a script and block record when dialing, the named tape and review rubric when studying, and the customer’s launch record when delivering. Heavy implementation details enter only when a production change is in scope.

## Walk a customer through the system

**Call.** A prospect asks whether urgent work is covered. Log the exact question and response against its recording. The operator’s practice session may show they forgot a line. It is not an extra customer objection. Compare any proposed script change to the approved line and keep one variable visible for review.

**Offer.** The website advertises a new monthly price. The spoken script still has the prior one. The checkout supports monthly payments, while annual billing is pending. Give the owner the conflicting surfaces and dates. Never “fix” the sale by choosing the lowest number or editing the protected script. A later decision must identify each affected renderer and which version a customer already accepted.

**Trial.** Create the first customer record only on the actual commitment trigger. It carries scope, owner, accepted terms, configuration references, test results, launch decision, review date and handoff. Verify the customer identity and routing using an authorized test. A connection reaching voicemail does not prove the intended service answered. The customer’s real data stays with the authorized system.

**Renewal.** A recovered booking has evidence of a callback and a confirmed appointment but no receipt. State exactly that. Do not book revenue. A weekly review can count appointments separately from confirmed work and collected payments. Use unknown when an external source is unavailable.

## What a fresh session should know

A trial may be running while a new script remains unapproved. The current customer record, offer evidence and script master answer three different questions. If the business shifts from development to operations, preserve that architecture, the reasons behind decisions and the relevant tools. Start an operations board with actual work. Never carry every unfinished development idea forward by default.
