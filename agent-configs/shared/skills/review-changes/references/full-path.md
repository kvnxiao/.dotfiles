# Full review workflow

## Assign review coverage

Assign one reviewer both [correctness-review.md](correctness-review.md) and [simplify-review.md](simplify-review.md), or only simplification for a cleanup request. When the scope has only a spec, its area files, and supporting research or public decisions, assign the shared [spec-review.md](../../review-spec/references/spec-review.md) alone. When it has them alongside other changes, also assign that contract to the reviewer. Read the assessment contract directly. Do not invoke the `review-spec` coordinator workflow again. When the scope includes a plan set under `.plans/`, include the absolute path to the [plan format](../../plan-from-spec/references/plan-format.md) in the rule files. Add a specialist only for a distinct contract or repository rule requiring separate investigation. Name that concern and the reviewer assigned to it. Run independent assignments in parallel.

For every review, including a follow-up, give the reviewer the resolved [assignment](../SKILL.md#resolve-the-assignment), the selected profile and absolute paths to [review-execution.md](review-execution.md) and the assigned assessment contracts. Include intended behavior and known uncertainties without copying the conversation or presenting the author's conclusions as evidence. Require inspection of the actual artifacts.

Use `reviewer` by default. Use `reviewer-deep` upfront only when the caller explicitly requests it. Use the model and effort from the host's agent definition when specified. If a named profile is unavailable, give a read-only subagent the same assignment and contracts. Match the profile's model and effort when its definition is accessible and the host supports overrides. Report any configuration limitation. If the fallback fails, report the failed assignment and the missing coverage. Do not retry the same configuration.

Keep each running review at its selected effort. After reports return, allow at most one focused `reviewer-deep` follow-up per workflow for unresolved correctness concerns that:

- Are marked reasoning-limited and have the needed evidence available.
- Have a concrete potential P0 or P1 consequence.
- Have not already been reviewed at the deep profile.

Pass the first reviewer's evidence and competing explanations; require an independent conclusion. Do not escalate a concern that is blocked on a missing requirement, test, log, or runtime observation. Reuse existing reviewers for ordinary clarifications. Report remaining uncertainty when a follow-up is unavailable or does not resolve it.

## Reconcile and apply

Wait for assigned reviews before changing reviewed files. Deduplicate findings by mechanism and location, keeping unresolved concerns separate from confirmed findings. Verify each finding against the target and applicable contracts; a reviewer's verdict alone does not establish acceptance.

In report mode, return verified findings without edits. In apply mode:

- Apply confirmed correctness corrections within the authorized scope.
- Apply confirmed simplifications only within the scoped files, with equivalent behavior, unchanged public interfaces, and settled design decisions.
- Do not apply unresolved or refuted items. Record every confirmed item skipped and its reason.

Correctness takes precedence over cleanup. Inspect fixes in-session with affected callers and contracts. Reassess changed behavior and invalidate stale evidence, including for edits to prompts or instructions. Do not repeat review of unchanged work or spawn another reviewer for routine fixes. If a correction requires an unsettled product or compatibility decision, report it and obtain that decision before applying the dependent change.

## Documentation and prose

Use `update-docs` with the selected mode to assess affected documentation according to its authority. Apply [documentation boundaries](../../write-spec/references/document-boundaries.md) during existing inspection; flag concrete violations without adding a separate relevance audit, reviewer, or mandatory organization report. Skip this assessment only for cleanup-only work that preserves documented behavior and design, and state that reason.

Use `audit-prose` with the selected mode on added or modified prose and requested prose-cleanup targets; for a reader-facing deliverable, as `audit-prose` defines it, `audit-prose` widens that scope under its own rules. A cleanup request does not skip this step when prose is in scope. In snapshot reviews, audit the selected prose. Skip only when no prose is in scope. Finish documentation before auditing prose; preserve meaning. After a prose correction to a prompt or instruction, recheck that it still directs the same behavior.

The coordinator applies edits. If documentation or prose investigation is delegated, require `mode=report` and apply accepted corrections in-session. Before delegating a prose audit that needs the cold-prose-reader pass from `audit-prose`, start `cold-prose-reader` from the coordinating session with the absolute path to the [reader contract](../../audit-prose/references/cold-prose-reader.md) and the inputs specified by `audit-prose`. Pass its flags and referenced-file suggestions to the delegate.

## Validate and finish

Run relevant formatting, linting, type-checking, and tests after the final edits. Follow the mode's side-effect boundary in [SKILL.md](../SKILL.md). Reuse passed checks only while their inputs remain unchanged. For suggestion-only cleanup, run a check only when needed to establish a proposal.

When the scope includes spec sets, the coordinator runs the sibling `review-spec` skill's [checker](../../review-spec/scripts/check_spec.py) with `uv run "<review-spec-dir>/scripts/check_spec.py" <path/to/SPEC.md>` once for each spec set, passing `--research <dir>` when research lives outside `docs/research/`. Reuse current results supplied by `review-spec`. Rerun after changes to checker inputs. Report an unavailable checker as incomplete validation, and handle reported errors under the selected mode.

For a failure, establish its cause before changing code. Classify it as pre-existing only when a baseline run or other evidence establishes that; a failure on a line the change did not touch does not prove the failure is pre-existing. Fix in-scope causes in apply mode and rerun affected checks. Do not repeat an unchanged failing command without new evidence. After two attempts with no new evidence or progress, stop that retry loop, report the blocker and failing command, and continue independent work. Report mode records the failure without repairing it.

Check that every assigned assessment returned or has a recorded limitation. Use the completion format in [SKILL.md](../SKILL.md); include remaining issues and verification gaps without repeating the reviewer reports.
