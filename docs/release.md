# Change and release procedure

Use [maintenance](../workflows/maintain.md) for pruning. Use [evolution](../workflows/evolve.md) for a lesson that changes the method. Operators may apply the method. Maintainers need authority over the files they change. A foundational revision calls for an engineer who can assess contrary evidence and evaluate the consequences across domains. A particular model ID is no qualification by itself.

## Propose a change

Name the failure, the owner of the existing rule and the smallest correction. Include a normal case, a credible counterexample and the unchanged boundary. Fix the root cause. Update any affected template, teaching path, test and versioned record. For a new portable procedure, add one situation to the main route table and an initial path with an observable check to the manifest. Avoid rewriting the same rule in several manuals.

Record a significant decision with its reason. The current checkpoint owns unfinished work. The changelog describes user-facing changes. The commit records implementation and removals. Do not mirror the entire history in the live entry.

## Version policy

Development releases use 0.x. During review, a candidate can append `-rc.N` to the proposed version, starting at 1. This identifies the exact files under review. The stable 1.0.0 version requires owner acceptance. Never infer publication or licensing authority from a version or tag. See the [release record](../CHANGELOG.md).

The supported interfaces are the shared entry, documented workflow names, manifest contract, CLI behavior and evidence semantics. Use MAJOR for incompatible changes, MINOR for backward-compatible features and PATCH for compatible corrections. A model observation alone need not trigger a release. An incompatible change needs a migration note and a recoverable baseline.

## Verify before tagging

1. Check that the intended package and private areas are disjoint. Inspect staged paths, diffs, authorship, history, examples, licensing and attachments. In a Git checkout, check that `git ls-files -- local` is empty and `git check-ignore --no-index local/operator.md` reports the path. Inspect the actual export even if these checks pass.
2. Update VERSION, CHANGELOG.md, the decision record where warranted, the manifest and the [review](../evaluations/review.md). Refresh evidence dates only after actual review.
3. Compare the source inventory, including new files, with the reviewed manifest. From a full trusted checkout run the [tests](../evaluations/README.md) and [installation checks](../evaluations/verify_release.py) below. Verify both study maps, omissions and resumption. Inspect the actual files a builder could read. Keep detailed findings in `evaluations/`. Check summaries, history and examples for clues to unseen tasks. Resolve missing sources, permission issues and broken controls. Record skipped cases.
4. Commit only reviewed paths. Verify the intended commit and clean worktree. For a candidate, prepare a clean copy from the declared files, match its contents to the reviewed commit, test it independently and stop for owner review.
5. After acceptance and release authorization, update the stable version and current records. Recheck the exact final tree and any newly authorized license. Create an annotated local tag matching VERSION, inspect its type and target, and verify an export of the tagged tree. Publishing, licensing and remote changes each need the corresponding authorization.

```sh
python3 -I evaluations/test_tools.py
python3 -I evaluations/test_archival.py
python3 -I evaluations/test_study.py
python3 -I evaluations/verify_release.py
```

Whole optional modules may be absent in an installation. Run `python3 -I tools/he.py validate .` and check the installed [study edition](../core/rehydration.md) there. A teaching copy that deliberately withholds maintenance files supports only engineering study. Keep software tests, comparison results and a decision to adopt features on their own merits separate.

To inspect a retired procedure, read the removal commit and view the old path at the last known good tag. Use an isolated copy for recovery. Avoid overwriting current work or rewriting a shared release. A rollback must also account for irreversible external state. No external action is undone merely by changing a commit.
