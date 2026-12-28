# Claude Opus 5.5

Evidence: provider documentation and untested local recommendations
Reviewed: 2026-12-27
Review-after: 2027-03-27
Revisit-if: the release is replaced, routing changes, the application changes what reaches the model or a local result contradicts this guidance.

## Source and scope

[Anthropic reference](https://www.anthropic.com/claude-opus-5-5). The provider describes coding, computer use and knowledge work. A separate [support benchmark](https://claude.dev/blog/unhobbling-agent-harnesses/) measured redundant lookup costs with this release.

## Candidate adaptation

Give one decisive source and check. Preserve a separate gate before an irreversible action. Test the value of instructions that demand repeated retrieval of unchanged evidence.

## Discriminating check

Compare a fixed lookup with a case where the value changes between preparation and submission. Dropping the second read in both cases would confuse redundant work with a real freshness requirement.

Record the builder, executor, runtime, effort, permitted inputs and dated observations separately. Preserve one working baseline before changing the instructions.
