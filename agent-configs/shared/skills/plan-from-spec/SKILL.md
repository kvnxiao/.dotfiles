---
name: plan-from-spec
description: Break an approved spec (SPEC.md and its area files) into a tree of implementation plans under .plans/, with tasks that cite requirement IDs, fixed shared interfaces, and acceptance checks. Use when planning the implementation of an approved spec or part of one; not for one-off plans without a spec, which host plan mode covers.
---

# Plan from a spec

Before writing or delegating work, restore any brainstorm state from the conversation or continuation summary and follow [Brainstorming boundary and conclusion](../brainstorm/SKILL.md#brainstorming-boundary-and-conclusion). This rule also applies if brainstorming starts during this workflow.

Apply [documentation boundaries](../write-spec/references/document-boundaries.md) when writing plans. Use [public decisions](../write-spec/references/decisions.md) when selecting an approach or recording a qualifying settled conclusion.

This skill writes a plan set that implementer sessions can execute without the conversation: a root plan, one child plan per vertical slice, and agent-only state files. Approving a plan does not authorize implementing it; `implement-spec-plan` implements an approved plan set.

## 1. Establish the baseline

1. Find the spec, using the first that applies: a path the user names, a location in the repository's instructions, the `specs/<focus-area>/SPEC.md` the request concerns, or `SPEC.md` at the repository root. When several focus-area specs fit the request, ask which one to plan; each spec gets its own plan set. Read the root and every area file the requested scope touches, and the requirements it cites in other specs. Follow those citations recursively and check the shared constraints in each referenced spec.
2. Act on the spec's state:

   | State                                       | Action               |
   | ------------------------------------------- | -------------------- |
   | No spec, `status: draft`, or open questions | Return `Needs spec`. |
   | `status: approved`                          | Continue.            |

3. Before writing plans or state, validate the spec, its dependencies and the research index from the repository root. Use the [checker](../review-spec/scripts/check_spec.py) from the sibling `review-spec` skill.

   ```sh
   uv run "<review-spec-dir>/scripts/check_spec.py" <path/to/SPEC.md> --fingerprint
   ```

   Pass `--research <dir>` when the project stores research outside `docs/research/`. Apply these rules each time you run the checker.

   - If it cannot run, report its stderr and stop.
   - For a spec or dependency error, return `Needs spec`.
   - For a research error, return `Blocked` with the affected evidence.

   Planning alone does not authorize changing specs or research. Keep the initial fingerprint in the conversation until reconciliation.

4. Treat pending feature, integration, performance, and deployment checks as plan inputs under [Approval readiness](../review-spec/references/spec-format.md#approval-readiness). Their absence alone does not invalidate an approved spec.
5. Read the research findings the planned behavior depends on. Recheck an `Observed in` finding against the installed version when the plan relies on it.

## 2. Inspect the repository

Inspect the source, tests, dependencies, and build setup the scope touches. Separate requirements the code already satisfies from those it lacks or satisfies in part; do not assume existing code conforms. A repository with only a spec is a valid starting point.

## 3. Map the scope

List the requirement IDs in scope, the ones already satisfied, and the ones out of scope with the reason. Map pending implementation and release checks to their requirements and include them in task acceptance or Definition of done; retain explicitly out-of-scope checks with their reasons. Never invent, rename, or retire a requirement; a change to a requirement goes through `write-spec`.

## 4. Settle the approach

Choose files, internal types, algorithms, libraries, and slice boundaries within the spec's permitted choices. Settle the interfaces between slices, module boundaries, and persisted formats the spec leaves open before dividing the work. Select mechanisms that serve the requirements; justify additional complexity when a simpler approach cannot meet them. Resolve each open question by its kind:

| Question                                                                                                                | Resolution                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| A routine implementation detail was not explicitly left open or deferred, and the spec permits the recommended approach | Choose it and record it in Shared decisions.                                                                                                          |
| An implementation decision was explicitly left open or deferred                                                         | Settle it with the user through `brainstorm`, even when the spec permits every option.                                                                |
| It needs a human's judgment, such as a trade-off between products or costs                                              | Settle it with the user through `brainstorm`.                                                                                                         |
| The answer changes an observable contract outside the spec's permitted choices                                          | Return `Needs spec` with the proposed change.                                                                                                         |
| A specific API or runtime uncertainty affects the implementation approach                                               | Plan a bounded investigation and block only dependent work. Missing feature code or an unrun acceptance test alone does not require an investigation. |

## 5. Write the plan set

If the plan set already exists, amend it under the format's amendment rules instead of replanning from scratch.

1. Read [plan-format.md](references/plan-format.md), and divide the work and write the plans under it in `.plans/<spec-slug>/`. For a spec set, give each area its own slices.
2. Create a state file, with every task `todo` and `review: pending`, for each child plan that has none. Maintain existing state under the format's amendment rules.
3. After reconciling the plan with the approved spec, repeat the fingerprint check from section 1. If the fingerprint changed, reconcile the changed obligations before proceeding. Copy the verified `spec-baseline` field into the root plan and check the plans from the repository root.

   ```sh
   uv run "<review-spec-dir>/scripts/check_spec.py" <path/to/SPEC.md> --plans .plans/<spec-slug>
   ```

   Fix plan errors and warnings about unlisted children or missing task state within the authorized scope. For each coverage gap, assign the requirement to a plan or explain its exclusion in the root plan's `out-of-scope` list. Rerun the check after corrections.
4. Run `review-changes mode=apply` as a snapshot of the root plan and these child plans, naming the spec as the governing spec:

   - The plans this run wrote or revised.
   - The plans whose `blocked-by` directly names a plan this run wrote or revised.
   - The plans whose `requirements` include a requirement that the reconciled spec change added, changed, or retired.

   For a new plan set, review every root and child plan. Otherwise, ask the reviewer in the review request to search the plans outside this list for those requirement IDs and the names of changed shared interfaces. Bring each finding that needs a decision to the user through `brainstorm`.
5. Present the plan set. When no question is open and the user approves it, set the root plan's `status: ready` and rerun the plan check. For wording-only reconciliation that preserves the approved plan, retain approval under the format's amendment rules. A missing or mismatched baseline requires reconciliation before implementation.

## Return

- `Done`: the plan set is saved. Report its path, the plan tree with blocked-by links, coverage gaps, the root status, and the first unblocked task.
- `Needs spec`: the spec is missing, unapproved, or needs a change. Report the requirement IDs and the proposed change.
- `Blocked`: a research error prevents validation or a decision that changes acceptance is unanswered. Report the blocker and the planning already done.
