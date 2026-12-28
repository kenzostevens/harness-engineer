# Gemini Helium

Evidence: provider documentation and untested local recommendations
Reviewed: 2026-12-27
Review-after: 2027-03-27
Revisit-if: the release is replaced, routing changes, the application changes what reaches the model or a local result contradicts this guidance.

## Source and scope

[Google reference](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/). Google positions Helium for high-volume work and reports efficiency gains in its comparisons. This does not establish identical model size, access, input support or improved attribution on a particular recording.

## Candidate adaptation

Treat it as a candidate when latency or throughput matters. Keep the same quality rubric and evidence requirements. Verify that the runtime exposes the needed input modality and output length.

## Discriminating check

For a batch of fictional records, compare unique accepted outputs, missing fields, retries, elapsed time and corrections per record. For a media task separately test timestamp coverage and attribution. Do not retire an older profile solely because a newer release exists.

Record the builder, executor, runtime, effort, permitted inputs and dated observations separately. Preserve one working baseline before changing the instructions.
