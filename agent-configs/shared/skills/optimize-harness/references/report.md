# Report format

Use this format for the step 6 design and for a report-mode reply.

## Ranking

Report lost requirements, unauthorized actions and incorrect routing first. A lower cost cannot compensate for a regression. For a deep comparison, separate live evidence, simulations and unscored cases. Report tool calls, user turns and elapsed time when observed.

Rank recommendations by the effect on correctness, safety and everyday user effort. Use frequency and net savings to break ties. Label inferred frequency. Estimate tokens removed per load times loads per request, subtract added reads and mark unknowns.

When traces are available, compare matched requests separately before totaling them. Distinguish startup instructions from tool results, repeated input across turns and delegate work. Report cached input according to the host’s accounting. Avoid counting it twice. A shorter file alone cannot establish lower total input, cost or latency. Report unexplained differences.

- **High:** a `truncates` finding, a broken reference, contradictory rules, or a gate a workflow can skip.
- **Medium:** a `risk` finding on a file a trace reads, repeated user intervention or avoidable work that materially slows a common request.
- **Low:** everything else.

## Report mode

Apply step 5's rules without `brainstorm`: put behavior-preserving fixes in one batch, give each behavior-changing recommendation its options, and state each question for the user in its recommendation.

## Sections

- **Baseline:** session start and delegate start per supported host from the analyzer, with configured estimates, observed runtime costs and unknowns separated.
- **Workflows and traces:** each workflow's inferred invariants, and each trace's reads, records written, estimated tokens, and estimated tool calls.
- **Recommendations:** each with its severity, whether it changes behavior, and its estimated saving. In report mode, list each one's options with the recommended option first.
- **Change summary:** each file added, deleted, or modified, and how each modified file changes: trimmed, amended to fix a behavior, moved, or merged. In report mode, summarize the recommended options.
- **Scripts:** each new script's command and failure branch.
- **Regression check:** In a proposal, state each skill's target and planned checks. For a comparison or final report, summarize before-and-after behavior, approved differences, regressions and fixes. Include paired results, evidence type and any gaps. Distinguish preserved behavior from demonstrated improvement.
- **Savings:** the baseline and the estimated cost per host after the change, and each traced request before and after.
- **Separate findings:** problems outside the scope or outside the repository, and analyzer findings you dismissed, with the reason.
