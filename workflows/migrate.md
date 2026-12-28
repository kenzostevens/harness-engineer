# Move, split, graduate or retire

Use when a source of truth or a working path changes. Read [lifecycle](../engineering/lifecycle.md). The inventory pass never moves anything.

1. Inventory live and historical material. Classify each area by function, such as routing, procedure, source, generated artifact, run record or suspected duplicate. Unfamiliar does not mean obsolete.
2. Look for incoming references in docs, code, relative paths, scripts, scheduled jobs, configs, shortcuts, imports, links from sibling projects and user habits. State what you could not observe. Look for case-only and Unicode name collisions. Establish the intended live destination and inspect its contents first.
3. Prepare the [move plan](../templates/migration.md). Identify every decision that changes authority, ownership, visibility or availability. Preserve branch history and independent repository boundaries. Apply the host’s authorization and backup rules.
4. In an approved migration, quiesce or account for active writers. Copy into an isolated destination. Verify files, hashes and permissions where relevant, or compare logical contents for container formats. Exercise one real read path and a recovery path. Keep originals intact until verified and removal is authorized.
5. Switch consumers together. Recheck redirects from old locations and public aliases. Leave one live authority. Stop if a consumer still needs the old path. A stop note should identify the new home and prohibit work from the retired copy.

A completed era may retain historical value even when none of its open tasks survive. Carry forward durable decisions and earned methods. Bring unfinished work only when explicitly still live. Revert by restoring the previous pointer and consumers without overwriting later edits.
