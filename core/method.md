# Designing a harness around the work

A harness is the combination of instructions, context, tools, state, permissions and feedback around a model. Its quality shows up in the result a person receives and how safely someone else can continue.

## Reconstruct one real job

Work backwards from the last useful artifact. Who received it? What did they do next? What was known at the time? Which observation would have made it wrong to continue? Look for an actual near miss, a correction by the operator or a repeated handoff. If the work is new, label a realistic example as hypothetical. Do not demand an interview for facts already in the project.

Describe the job in a sentence a new operator can test. “After each meeting, file a checked record and surface only decisions that change tomorrow’s call.” This lets you choose what to store and what to omit. “Make sales more efficient” leaves too many different outcomes indistinguishable.

## Allocate responsibility

| When the work needs | Give responsibility to | Example |
|---|---|---|
| A count, exact transformation or invariant | Code, if a repeatable check is worth maintaining | Reconcile unique handoff IDs against a receipt. |
| Interpretation in a specific context | The model with relevant examples and an evidence standard | Explain which sentence changes a call. |
| A consequential choice or commitment the operator holds | the operator through an explicit decision | Approving a changed offer or sending an external draft. |
| Recovery after a session ends | The project’s authoritative record | Last completed step, output, unresolved exception and next safe move. |

## Weigh the alternatives

The first job exposes both friction and opportunity. Imagine doing it again after a likely change. Where would a person have to supply context, coordinate edits or repeat a difficult judgment? What could they now try that used to be impractical? Compare that benefit with the extra setup, maintenance and recovery burden. A musician may value hearing an alternate arrangement immediately even when it saves no time.

A complex implementation can be easy to use. Six lines of history might be enough for an occasional decision. With daily changes and multiple consumers, a single operation that previews and updates all affected views can justify substantial code. If the future is speculative, preserve a good example, a stable identity or a reversible choice. Wait for evidence before building the larger mechanism.

An answer can end in chat. A one-off comparison might need a note. A repeatable judgment can start as an example-backed prompt. A recurring operation with distinctive triggers earns a skill. A process with multiple durable inputs, owners or handoffs may earn a workspace. Use an ordinary program when the answer is determined by the input. Choose automation only when the trigger, authority, failure response and stop condition are known.

## Keep the right constraints

A rule is easier to maintain when its failure is explicit. “Hold a second import if a prior receipt exists” prevents duplicate delivery. “Read everything twice” offers no comparable failure definition. Preserve decision rights, evidence requirements and irreversible ordering. Let the model choose the rest where a reliable outcome check exists.

## Close the design

Follow a representative result through use and, for continuing work, a realistic change or interruption. Can a fresh reader find the current artifact, tell what happened, know what remains uncertain and take the next authorized action? Identify what was actually verified. A design diagram alone cannot establish that a live system works.
