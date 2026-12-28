# Optional local configuration

No setup is required. If personal preferences or machine details affect several jobs, create a private `local/` folder beside the shared entry. Keep disposable output and private evaluation results outside the distribution. The included ignore rules exclude this local folder from ordinary Git adds. They cannot untrack a file or prevent an explicit override.

Start with the file that fits the preference.

* `local/operator.md` — study depth for construction or redesign, communication needs, established aliases and any explicit “do not remind me” conditions.
* `local/environment.md` — local tool locations, allowed working directories and how to check availability. Avoid credentials, raw client material and account recovery data.
* `local/models.md` — available builders, ordinary executors, local limitations and a review date. Describe account availability without storing keys.

For example, create `local/operator.md` with the agent’s help or write it yourself.

```markdown
For new systems, study the full engineering edition first.
For a bounded repair, read the handoff and affected files.
When I ask for a comparison, show the options before editing.
```

This changes how the agent prepares and presents work. A preference grants no access to a protected file.

Use the local notes only when configured by the operator and relevant to the active decision. A past preference cannot override an explicit correction. Do not include these files in a public bundle, teaching packet, prompt for another service or issue report. Check ignored paths and inspect the distribution from a fresh copy before sharing.

The ignore rules in `.gitignore` are applied by Git. Review them before creating private material.
