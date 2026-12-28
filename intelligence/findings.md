# Evidence behind the method

Evidence: published research, provider studies and engineering interpretations
Reviewed: 2026-12-27
Review-after: 2027-06-27
Revisit-if: independent replication contradicts a claim, the task changes or a supported runtime changes its behavior.

## Which constraints help?

[Anthropic’s harness study](https://claude.dev/blog/unhobbling-agent-harnesses/) reports higher costs for repeated lookups and indiscriminate review on one support simulation. It also explicitly describes deliberately inserted defects. Test removal against actual tasks. Keep identity, scope, authority and receipt checks that prevent real harm.

[FreeHand](https://arxiv.org/abs/2612.02442) studies differences between preset procedures and general tools across models. Its [implementation](https://github.com/microsoft/FreeHand) offers a hypothesis about discretion, not a reason to grant shell access to every operator. The [Astra guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) highlights noisy triggers and overly broad mandatory reading. Use negative routing cases alongside positive ones.

## Where can knowledge live?

[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) and its [workspace design skill](https://github.com/RinDig/icm-architect) show how the file structure can express sequence, scope and state. A transactional queue still needs a safe owner for concurrent changes. [The wiki proposal](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) motivates compiling durable subject pages. Keep supporting evidence and revisions visible.

[An operator starter](https://github.com/nateherkai/AIS-OS), [an expanded assistant](https://github.com/alirezarezvani/gaios), [a personal context system](https://github.com/danielmiessler/LifeOS) and [a requirements-first approach](https://github.com/coleam00/second-brain-starter) inform the distinction between identity, reachable sources, procedures and actual recurring results. Selected local reference copies were reviewed. Personal information and default service access are not universal requirements.

## What should be measured?

[Specialized engineering workflows](https://github.com/garrytan/gstack) illustrate separable review responsibilities. [The experiment loop](https://github.com/karpathy/autoresearch) isolates the editable part from the evaluator and fixes the resource budget. [Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) informs the distinction between activity and user-visible symptoms. [OWASP’s prevention guide](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) informs the separation between untrusted material and authority. These are design references. No claim of production certification follows.

**Derived recommendation.** Track independent acceptance, failure conditions and the operator's repair time. A measured change to latency is an improvement only within the preserved quality and safety boundary.
