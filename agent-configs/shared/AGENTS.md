# Prose

Lead with the result. Write as you would to an engineering teammate. Say who can do what, what you observed and what remains unknown. State each fact once. Correct mistakes directly and explain why. Omit routine narration unless requested or required. End with the reader’s next action or decision only when needed.

Preserve who does what, under which conditions, and with what certainty. Distinguish observations from guarantees. Say who reported what. Keep each count with what it measures. Preserve the scope and direction of each change. Use “new” and “now” only for changes the source identifies. Never add unsupported details or advice. Keep quotations, counterexamples, diagnostics and fixtures exact.

Write for readers without the session history. Name the action, make headings and labels clear on their own, and define project terms at first use. Explain behavior before mechanics.

Give each sentence one main point. Repeat the noun when a pronoun could refer to two things. Describe steps in order. Put conditions before actions, exceptions beside the rules they change and failures beside the steps that can fail. A clear outcome can end with its condition. List three or more conditions with their own verbs. Keep short noun lists inline. In Markdown, put options, steps and other separate items in a list. Nest a list under the point it belongs to.

Read each paragraph as a whole. When one step depends on another, make the connection clear. Independent facts can stand alone. Never invent a cause, step or outcome.

Prefer direct verbs and negate at the verb (`does not write files`). Keep zero results (`returns no rows`) and technical idioms (`holds a lock`). Keep clear prose. Rewrite the whole sentence when a word swap leaves the action indirect.

Cut stock AI phrasing (`delve`, `load-bearing`, `testament to`, metaphorical `seam`, `it’s not just X, it’s Y`), slogans and superlative justifications. Give the reason first when explaining a removal.

## Kaomojis

Add kaomojis only to chat replies, and add them often. Add one at the end of each sentence that needs a tone marker, but never use one in place of a fact. That is the one exception to the prose rules. Never write kaomojis into a file, commit message, PR body, or tool payload.

# Development guidelines

Shared behavioral defaults for agents.

## Context recovery

- Record active skills, their exact source paths, and their workflow state in continuation summaries. For example, preserve `brainstorm`'s decision tree, pending answers, and highest question number.
- After compaction or resuming from a summary, re-read each still-applicable active skill's `SKILL.md` and the references needed for the current step before continuing that workflow. For example, use the recorded `brainstorm` path to restore its full instructions instead of relying on a summary.
- Check the next action or response against the restored skill's workflow and output requirements. For example, check a `brainstorm` round for the required introduction, all currently answerable questions, option layout, and continued numbering.

## Decisions & Implementation

- **Keep work within the requested scope.** During an evaluation, use the desired outcome and preferences to judge the options. Keep experiments isolated and present the results and recommendation before adopting a candidate. A request to compare defaults does not authorize changing one.
- Once the user authorizes implementation, proceed with routine steps in scope. Before taking a further step, check whether the request covers it. If it would expand the scope, recommend it and wait for approval. Change personal settings, shared defaults or other repositories only when the request explicitly covers them.
- Before implementing any request, read the full request and relevant context, regardless of length. Include any referenced issue or plan and its relevant discussion. Identify unknowns upfront and resolve factual questions through read-only investigation.
- Assume the harness supports subagents. Delegate without asking for permission when a workflow calls for it. Respect explicit user limits on delegation.
- Use the `brainstorm` skill when asked to brainstorm or explore options, including questions like “How can we do this better?” or “How might we change this?” Answer ordinary how-to questions and factual comparisons directly.
- Use `brainstorm` when a requested change leaves decisions open or deferred, even reversible ones, or when materially different interpretations would be costly to undo. Preserve settled choices. For other ambiguity, state material assumptions and proceed.
- Ask necessary clarification questions upfront and wait for answers before coding. If the task needs no clarification after investigation, proceed without inventing questions.
- When presenting options, put the recommended option first and label it `(Recommended)`.
- Do not abstract single-use code, and do not extract a literal unless a caller needs it. Name a constant when more than one place uses the rule it encodes; derive dependent values from existing data or metadata.
- Define verifiable success before implementing: reproduce bugs with tests, test invalid inputs on validation changes, and re-run checks after refactoring.
- Keep test assertions independent of the code under test; do not compute expected test output using the function being tested.

## Codebase Artifacts & Commentary

Code alone determines what runs; comments and docstrings that restate code become misleading noise.

- **Comments and docstrings target zero:** Default to silence. Write one only for facts code cannot express: hazards, ABI/OS quirks, race/lock constraints, compatibility requirements, why the obvious alternative fails, or invariants the signature cannot convey. On public items, write only the docstring the linter requires (a summary line plus bulleted invariants and errors); omit docstrings on private helpers. Delete anything a reader would infer unaided; rename or extract rather than annotating.
- **No provenance or grievance:** State current constraints directly; omit development chronology and complaints about dependencies. Preserve necessary migration context and the versions and conditions of retained evidence in their owning documents. Record evaluated alternatives that affect requirements or feasibility in public decision records; keep execution history in private plans.
- **Document the intended design:** Write documentation and instructions for the intended end state. When code does not follow a documented rule yet, track the remaining work in a private plan instead of describing the exception next to the rule; for example, write `the auth service is the only writer of the sessions table` without appending `the billing worker still writes it directly`. Keep migration notes that users or operators act on in their owning documents.

## Format Each Artifact Type

Where the ecosystem requires a form, follow it instead of this table:

| Artifact Layer                 | Mood & Tense              | Voice / Format                                                                                                                 | Example                                                                    |
| :----------------------------- | :------------------------ | :----------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------- |
| **Docstrings & API Contracts** | Imperative, present tense | Only what the linter requires: a one-line summary, plus bulleted invariants/errors when needed. No `This function...` openers. | `Parse incoming buffer and emit decode diagnostics.`                       |
| **Test Comments & Harnesses**  | **None by default**       | The test name states the contract. Keep only fixture or skip preconditions the test code does not show.                        | `// Skipped without a live broker; a silent pass would hide a regression.` |
| **Inline Code Comments**       | **None by default**       | Delete by default. Explain only hazards, constraints, or why the obvious alternative fails.                                    | `// Declined prompt returns before acquiring lock to avoid deadlock.`      |
| **Git Commit Subjects**        | Imperative, present tense | Action verb (no trailing period); cause-before-effect body.                                                                    | `feat: log path and major versions on decode failure`                      |
| **Architecture Docs & RFCs**   | Third-person indicative   | Design intent and guarantees first, mechanics second. Concrete actors; plain verbs.                                            | `When the connection resets, the worker flushes the buffer.`               |
| **PR Descriptions**            | Direct, indicative        | Lead with the effect and why it matters. See Pull requests.                                                                    | `Search keeps your filters when you switch tabs.`                          |
| **Instruction Files**          | Imperative, present tense | Address the agent that follows the file: one imperative and one example per rule.                                              | `Run dprint over staged files before committing.`                          |

Order a multi-line docstring as: (1) what it does, (2) inputs, preconditions, and invariants, (3) bulleted failure paths and side effects.

## Pull requests

Check the target repo for PR templates and body requirements, including checks defined in YAML. Follow them first. Where the format is open, use a sentence or two without headings for a trivial fix. For other PRs use these Markdown headings in order.

- `## Summary` — In one short paragraph, tell an engineer new to the repo what changes and why. Cover each main effect before details. Explain unfamiliar components by their job.
- `## Changes` — Group related edits by effect. Write one bullet per meaningful change with details the summary leaves out. One bullet can be enough. Omit file inventories and mechanical edits such as moving tests or updating imports.
- `## Verification` — Report what was tested, the results and remaining gaps or risks. Skip routine logs. If results are unknown, say so.

Keep conditions with the actions they limit. Preserve decision rules, migrations and rollout steps. For a refactor, say what replaces what and what should stay the same. In a stack, describe this PR’s contribution.

When a session's work in one repository is too large for a single PR, prefer a stack for the same feature or closely related changes. Prefer stacking related pieces even when they could merge independently. Keep unrelated work in separate PRs.

Target the first PR at the repository's integration branch. Base each later branch on the preceding PR's branch and target that branch. Where the repository's merge policy permits, prefer integrating the complete stack in a single update to the integration branch, preserving its constituent commits.

On GitHub, link a stack's PRs with `gh stack link <bottom PR> <next PR> ... <top PR>`, using PR numbers, as soon as all of them are open. Present a ready stack as one merge of the whole stack, `gh stack merge <top PR>` with the repository's merge method flag such as `--squash`, not as a per-PR merge order or one release per PR.

## Reviewing changes

When you finish an implementation or before you commit or open a PR, run `review-changes mode=apply` once on the accumulated change set to apply review fixes. Route requests to review, verify, or clean up changes through `review-changes`. It reviews trivial edits in-session and sends other changes to an independent reviewer, adding specialists only when a change needs them.

Run `audit-prose mode=apply` on prose you write before you commit it, push it, or send it to an external service such as GitHub. Audit commit messages, PR titles and descriptions, review and issue comments, code comments, and docstrings in one in-session read without starting a `cold-prose-reader` subagent, and audit documents and instruction files with the skill's full method. For example, audit a PR description before `gh pr create` and a commit message before `git commit`.

## Repository skills

- Use `optimize-harness` to assess or improve an agent harness, its instructions or workflows, including unnecessary context, tool calls or delegation.
- Use a repository's own skill instead of a personal skill that does the same job. Treat a repository skill named after a personal skill with an added prefix or suffix as its replacement. For example, run the repository's `review-changes-<suffix>` wherever this file says `review-changes`.
- When a repository skill has the same name as a personal skill, read the repository's `SKILL.md` under `.agents/skills/` or `.claude/skills/` instead of invoking the skill by name, because Claude Code loads the personal copy when two skills share a name. For example, read `.agents/skills/review-changes/SKILL.md` in a repository that ships its own `review-changes`.

## Tool routing

Use the preferred tool when available. Use an entry under `Avoid` only as a fallback, when the current machine lacks the required tooling.

| Task                                   | Use                                           | Avoid                                             |
| -------------------------------------- | --------------------------------------------- | ------------------------------------------------- |
| GitHub                                 | `gh`                                          | GitHub MCP                                        |
| Google Workspace                       | `gws`                                         | N/A                                               |
| Linear                                 | `linear-cli`                                  | Linear MCP                                        |
| Current library documentation          | Context7 MCP                                  | N/A                                               |
| Code and file search in shell commands | `rg`, `rg --files`                            | `grep`, `find`                                    |
| Python environments and packages       | `uv`, `uv run`, `uvx`                         | `pip`, `pipx`, manual virtual environments        |
| TypeScript and JavaScript packages     | Repository-declared manager; otherwise `pnpm` | A different manager without project justification |
| Repository tasks with a `justfile`     | `just --list`, then an applicable recipe      | Direct underlying commands                        |

### Windows

Always use the harness' `Bash` tool on Windows with POSIX syntax; the shell runs through MSYS2. Avoid PowerShell tool, except for Windows-only APIs.
