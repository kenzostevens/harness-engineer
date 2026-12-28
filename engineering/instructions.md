# Prompt engineering and instruction review

For each rule in doubt, identify its owner, triggering situation, prevented failure and evidence that it still matters. Do not infer authority from uppercase words or the most recent file modification.

| Example | Kind | Treatment |
|---|---|---|
| “Never send a prospect draft.” | Decision right | Keep at the action boundary. A model upgrade cannot grant permission. |
| “The current campaign is North.” | Changing fact | Point to the current campaign record. Keep dates in history. |
| “Always read the entire style archive.” | Context workaround | Determine when historical comparison changes the outcome. Keep an immersion route. |
| “Always double-check everything.” | Unspecified verification | Name the failure and the check that would catch it. |
| “Every output row must come from an approved input.” | Invariant | Enforce in code where possible and show how failures stop handoff. |
| “Use these exact spoken words.” | Approved artifact | Cite the master and permitted variants. Preserve wording. |

## Why the instruction exists

A general command to be concise may have corrected one older model. A sample demonstrating the rhythm of the operator’s actual speech remains informative across models. A narrow command interface may look restrictive but enforce a critical permission boundary. Remove a restriction only after deciding which case you are looking at.

Avoid incompatible instructions such as “resume the next campaign” in the entrance and “paused” in state. State the rule once, name what overrides it and link from other places. Preserve the old decision as historical evidence. When changing a rule, update any test or generated copy that would otherwise restore the old behavior.

## Rewrite with a discriminating example

Weak instruction — “Be extremely careful with every customer file.”

Useful instruction — “Before replacing a customer export, match its customer ID to the requested record. A mismatch blocks replacement. A preview can still be produced in a separate draft folder.”

The second version protects a specific outcome and lets unrelated work continue. A test should reject the wrong customer and allow a harmless preview. An agent asking for permission at both steps suggests the boundary is too broad.

For systematic review, [audit](../workflows/audit.md) a sample of real requests. Do not install a universal instruction length limit or assume every categorical phrase is wrong.

## Start from an outcome and one difficult example

For a meeting recording, a compact request might say “Transcribe the whole recording in the original languages, with timestamped speaker turns. Use the audio and visible names for attribution, flag uncertainty and mark screen changes that affect the decision.” Supply the relevant confirmed names and one example if a precise output format matters. Dictating twenty formatting rules before observing any failure can conceal the one behavior that actually matters.

If a previous model attributed every answer to the host, retain a challenging exchange as a fixture. Compare its attribution and coverage with and without the extra coaching under the intended model. Keep the source-language requirement and uncertainty policy fixed. A shorter prompt that drops an objection fails. A longer prompt that earns no improvement costs attention. This comparison is a proposal, not a claim about which prompt wins.
