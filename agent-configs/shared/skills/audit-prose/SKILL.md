---
name: audit-prose
description: Review or rewrite technical prose for clarity, stock phrasing and fidelity to the source. Use for documentation, instructions, PRs, commit messages, comments and docstrings.
---

# Audit prose

## Select the mode

Honor explicit user constraints first, then the caller’s mode. Default to `mode=report` for reviews and suggestions or `mode=apply` for corrections, cleanup and rewrites.

- **Report** one bullet per correction with its location, reason and proposed wording. For example, “Line 4 — Define ‘Relay’ at first use. Write ‘Relay (the handoff queue)’.” Omit praise and commentary on correct passages. If there are no findings, write only “No issues found.” Do not edit.
- **Apply** corrections only to the selected prose. For inline text, return only the requested rewrite by default. Don’t append a question about a detail you can leave as written. Omit explanations and suggestions unless requested.

Use the same checks in both modes. Follow the requested format. If asked, summarize the review actions in one sentence. Always disclose a missing required reader pass and list unresolved linked-file suggestions separately, even for a clean result. Omit empty sections.

## Resolve scope

Honor the user’s limits and any supplied targets, revisions and exclusions. Read surrounding text for context. Never edit or suggest changes outside scope, except for the separate linked-file suggestions below.

- For a named snippet or snapshot, review the selected text or files in full. For a diff, review only added or modified prose, including in instruction files and code.
- Without a target, use the staged and unstaged changes from `git diff HEAD` plus untracked files from `git status --porcelain`.
- Review reader-facing documents, pages, proposals, READMEs and PR descriptions in full on every pass, even for a caller-supplied diff, unless the user explicitly narrows the scope.
- For a spec amendment diff, review each changed section in full instead. Start at the nearest heading above each change or deletion and stop before the next heading of the same or higher level. Before the first heading, review only the introduction.

Review short prose in one in-session read. Skip the independent reader for commit messages, PR and issue titles and descriptions of any length, review and issue comments, code comments and docstrings.

## Check what an independent reader understands

Run the `cold-prose-reader` pass before reviewing a document or instruction file you or the delegating agent wrote, or whose authorship is unknown. This includes skills, prompts and agent definitions. Skip short prose as defined above. Reuse a supplied reader report instead of starting another reader. If the user excludes subagents, skip the pass and disclose the omission.

1. Start a fresh `cold-prose-reader` with the artifact’s absolute path or inline text, scoped lines, intended audience if known, repository root and absolute path to the [reader contract](references/cold-prose-reader.md). Give it no session history or explanations. If the named agent is unavailable, start a read-only subagent on the fastest available model with the same assignment and contract. If the reader cannot run, disclose the missing pass and continue the audit.
2. Have the reader inspect the whole artifact and its local references. Resolve each in-scope flag with the fewest words needed. Dismiss it only if the meaning is already clear at that point from the text or its references, common software knowledge or the audience’s expertise. Use a later definition to explain the term at first use. Never dismiss a flag solely because the definition comes later.
3. Assess linked-file suggestions the same way. In both modes list unresolved suggestions separately with `path:line`. Do not edit those files.

## Review the prose

Lead with the result. Write as you would to an engineering teammate. Say who can do what, what you observed and what remains unknown. State each fact once. Correct mistakes directly and explain why. Omit routine narration unless requested or required. End with the reader’s next action or decision only when needed.

Preserve who does what, under which conditions, and with what certainty. Distinguish observations from guarantees. Say who reported what. Keep each count with what it measures. Preserve the scope and direction of each change. Use “new” and “now” only for changes the source identifies. Never add unsupported details or advice. Keep quotations, counterexamples, diagnostics and fixtures exact.

Write for readers without the session history. Name the action, make headings and labels clear on their own, and define project terms at first use. Explain behavior before mechanics.

Give each sentence one main point. Repeat the noun when a pronoun could refer to two things. Describe steps in order. Put conditions before actions, exceptions beside the rules they change and failures beside the steps that can fail. A clear outcome can end with its condition. List three or more conditions with their own verbs. Keep short noun lists inline.

Read each paragraph from the audience’s perspective. Can the reader tell who does what, in what order and under which conditions? Fix unclear references and tangled clauses. When one step depends on another, make the connection clear. Leave independent facts alone. Never invent a cause, step or outcome.

Check claims against the available sources. Keep the difference between an action and its result. For example, the delay before a client sends a request does not tell you when the reply arrives. Distinguish missing evidence from a contradiction.

Prefer direct verbs and negate at the verb (`does not write files`). Keep zero results (`returns no rows`) and technical idioms (`holds a lock`). Keep clear prose. Rewrite the whole sentence when a word swap leaves the action indirect.

Cut preambles, slogans, wordplay, personification, rhetorical contrasts and superlative justifications. Give the reason first when explaining a removal. For example, write “Because readers ignore the field, the migration drops it.”

Use these examples to spot stock phrasing. Identify what the phrase obscures or adds without support before flagging it. Keep literal technical uses, quotations and fixtures intact.

`delve` · `load-bearing` · `seam` / `seams` (as a metaphor) · `steelman` / `steelmanning` · `tapestry` · `showcasing` · `seamless` · `testament to` · `at its core` / `at its heart` · `sits at the intersection of` · `underscores the importance` · `it's not just X, it's Y` / `less about X than about Y` · `plethora` · `crucial` / `pivotal` · `leverage` (as a verb) · `fostering` · `unpacks` (meaning explains) · `interrogates` (meaning examines)

Make a correction only if it improves understanding, restores accuracy or satisfies an explicit requirement. Leave clear wording alone when the only difference is taste.

Preserve the actor, interface and limits. For example, change “The portal provides a way for teams to export logs” to “Teams can export logs from the portal.” Group failures by outcome. Prefer literal descriptions over project shorthand or invented verbs. Keep common engineering terms. Assume an engineer outside the project unless the audience is specified. For a checklist or reference, assume the agent applying it has the input at hand.

Follow the conventions for each artifact. Keep comments only for facts the code cannot express, such as lock ordering or compatibility constraints. Omit private helper docstrings. Keep only what the linter requires for public items, including invariants and failures. State current constraints without grievances. Preserve migration steps, evidence conditions and versions in their owning documents. Record consequential alternatives in public decision records and execution history in private plans.

## Review a pull request body

Check the structure only when reviewing the full body. For a narrower request, review only the selected text. Do not infer rules for situations the text does not cover.

Check the target repo for a PR template and body requirements, including checks defined in YAML. Follow them first. Preserve required headings, links and checklists. Where the format is open, a sentence or two can cover a trivial fix. For other PRs, keep or restore these Markdown sections in order.

- `## Summary` — Read the short paragraph on its own. Can an engineer new to the repo explain each main effect and why it matters? Explain unfamiliar components by their job.
- `## Changes` — Group related edits by effect. Give each meaningful change one bullet that adds detail beyond the summary. Keep decision rules, migration steps and rollout order. Cut file inventories and mechanical edits such as moving tests or updating imports.
- `## Verification` — Keep what was tested, the results and remaining risks or gaps. Cut routine logs. If results are unknown, say so. Missing results do not mean nobody ran tests.

Leave clear sections intact. For a refactor, check what replaces what and what should stay the same. In a stack, isolate this PR’s contribution.

Check what each qualifier modifies. Keep the same actor, event and sequence as the source. “Only owners can export” rules out other users. “Owners can export” loses that restriction.

## Verify the result

Compare each changed paragraph with the original. Check actors, qualifiers, timing, numbers, negation, exceptions, error codes and uncertainty. Supplying configuration does not imply applying it. Keep an unspecified detail as written when the edit can proceed without it. If a required correction depends on a missing fact, leave that claim unchanged and name the missing fact once or ask for it. Keep every proposed correction in scope.

Edit only prose. Never change logic, identifiers or test assertions. For string literals, report issues without editing the text unless it is a docstring printed as CLI usage. Leave wrapping to formatters. Do not run formatters, linters, tests or builds, or start subagents other than the independent reader.
