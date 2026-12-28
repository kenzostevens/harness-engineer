# Skill engineering

A portable skill is a reusable decision procedure that an agent can follow from a Markdown file. It can reference scripts, examples or domain standards. A Markdown reader can learn the procedure even when an unavailable tool prevents execution.

## Select the discovery mechanism

| Form | When to use it | Main failure |
|---|---|---|
| Manual file | Rare task or deliberately explicit invocation | Nobody knows it exists. Supply an example request. |
| Routed procedure | A recognizable job recurs across clients | Overlapping triggers. Give one close non-match. |
| Native adapter | A tested benefit needs a host picker, metadata or hook | Multiple copies drift. Generate adapters or point to the master, then test discovery. |
| Ordinary tool | The result is determined by validated inputs | An agent can bypass a critical precondition. Enforce it in the tool. |

An unfamiliar runtime can teach a reusable adapter. For example, [conversation adapters](../conversation-archival/adapters.md) can save a tested format mapping once, discover it in a fresh process and stop on schema drift. A successful mapping on one export does not qualify unrelated versions or applications.

A short route explains when to open the procedure. The procedure states its scope, required inputs, judgment, output and check. Give an order only where a later step relies on an earlier one. Keep source text and changing facts at their owners. A deeply nested procedure that only says “read the next file” wastes context too.

## Example entry

```markdown
| Situation | Open |
|---|---|
| Reconcile attempts for a completed shift | [Reconcile](skills/reconcile.md) |
| Draft the next shift’s opener | [Prepare](skills/prepare.md) |
```

“Help with a shift” is ambiguous. Use recent context or ask whether the user is preparing or reconciling. “How would reconciliation work?” opens the procedure to explain it without initiating a data pull.

For a large collection, route to a domain index before the individual skill. Use a hierarchy only once it makes real tasks easier to locate. Test from the operator’s actual starting directory. A native adapter named SKILL.md is optional.

## Definition of working

Check a positive request, near miss, missing dependency and conflicting input. Confirm that another file-reading agent can find the procedure from its entry. Compare the actual outputs before shortening it. A smaller executor might need a state table or a precise example. Never assume placing a file on disk guarantees activation.

Use [the portable template](../templates/skill.md) or the [optimization workflow](../workflows/optimize.md).
