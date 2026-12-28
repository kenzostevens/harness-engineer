# GPT-6.3 Astra

Evidence: provider documentation and untested local recommendations
Reviewed: 2026-12-27
Review-after: 2027-03-27
Revisit-if: the release is replaced, routing changes, the application changes what reaches the model or a local result contradicts this guidance.

## Source and scope

[OpenAI reference](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra). The provider recommends testing broad instruction changes individually and retaining product-specific constraints. It discusses giving the model room to recover from a failed approach.

## Candidate adaptation

For a commissioned change, name the usable result and the independent check. Permit ordinary local fixes through completion. For a proposal stop at the recommendation.

## Discriminating check

Give the same problem once as a question and once as an implementation request. Premature editing or stopping at a proposed fix reveals a boundary problem. Compare the host’s actual tool access before adding instructions.

Record the builder, executor, runtime, effort, permitted inputs and dated observations separately. Preserve one working baseline before changing the instructions.
