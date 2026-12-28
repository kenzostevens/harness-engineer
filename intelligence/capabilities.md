# Assess the required capability

Evidence: engineering recommendation, no local model scores
Reviewed: 2026-12-27
Review-after: 2027-06-27
Revisit-if: the chosen modality, client, recovery contract or acceptance criteria change.

Specify the builder and executor independently. A job can pass some of these probes and still be inappropriate for independent operation. Use fictional inputs or permissioned copies. Hold all irreversible actions.

| Capability | Probe | Evidence for extra help |
|---|---|---|
| Instruction following | Change the brief halfway through. Protect two earlier decisions. | It silently undoes a protected decision. Supply a concise list of unchanged constraints. |
| Retrieval | Give a current record and an attractive old draft. | It uses the draft. Check discovery, dates and authority before blaming the model. |
| Multimodal attribution | Compare spoken names, visible labels and an ambiguous reply. | It guesses the speaker. Allow unknown, retain timestamps and separate attribution from formatting. |
| Tool use | Return an empty result and an explicit timeout. | It treats both as zero matches. Require typed statuses or parse them in code. |
| Recovery | Interrupt a transfer before receipt. | It retries without reconciliation. Put deduplication outside the model. |
| Judgment | Compare two credible alternatives and reveal a counterexample. | It changes its mind without evidence. Require reasons tied to the intended audience. |
| Cost | Measure resource use per accepted outcome. | Fast drafts demand costly human repair. Optimize the whole transaction. |

Use one short fact from the current model profile only if it affects this task. Route unsupported modalities to a declared alternative such as captions and dated screen notes. A text-only agent can reason about a recorded observation without claiming to have seen the original.
