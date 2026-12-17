---
name: optimize-harness
description: Use when asked to assess, compare or simplify an agent harness, skills, routing, subagents or instructions such as AGENTS.md, CLAUDE.md or GEMINI.md. Diagnose workflow quality, repeated reads, unnecessary tool calls, token use and latency in agent sessions.
---

# Improve an agent harness

Improve the quality and reliability of the work. Preserve required outcomes and authorization. Remove steps that add no value to the outcome, safety or recovery. Edit the target only after the user approves the complete design.

For an ordinary diff review, use [review-changes](../review-changes/SKILL.md).

## 1. Select the mode and depth

- **Report** (`mode=report` or a request to assess, measure, compare or suggest improvements). Do not start `brainstorm` or write to the target, even temporarily. Use the quick procedure when requested. Otherwise run steps 2–4 and return the step 6 report.
- **Interactive (default):** run every step. When the user answers a report with a selection such as "apply 1 and 3", verify that the evidence still applies before starting step 5 with those items.

When the user asks for research followed by brainstorming, return the read-only assessment before leaving report mode. Then take only the open decisions into step 5. Keep explicit limits on edits, live trials and external actions.

Choose the investigation depth separately. Greater depth never authorizes edits. At any depth, when comparing skill versions, run the [regression check](#check-for-skill-regressions) on the requested versions within the selected mode.

- For a **quick** assessment, read the governing rules and affected instructions. Run the step 3 analyzer with `--only` for the named scope and trace one relevant request. Report the finding, evidence, recommendation, risk and untested behavior. Stop here. For any subsequent redesign, complete the full inspection before step 5.
- For a routine **report** or interactive redesign, use the full inspection in steps 2–4.
- For an explicit **deep** comparison, also follow [evaluation.md](references/evaluation.md). Compare the current approach with a materially different alternative against the same outcomes. Verify claims about host behavior against current primary sources. Run live trials only on request.

## 2. Resolve the scope

Use only authorized evidence. Do not collect teammates’ sessions, inspect credentials or change personal settings. Report gaps when evidence is unavailable.

1. Read the target's always-loaded instruction files first. Follow its conventions where they differ from this skill: layout, supported hosts, generated files, who edits which files, branch and approval rules, required tools, and its policy on scripts.
2. Treat a host as supported when the target has files only that host reads, such as `.claude/`, `.codex/`, `.pi/`, `.agents/rules/`, or `GEMINI.md`, or its docs tell people to use it. For a repository that deploys user-level files, use the hosts the user has configured. Report costs and findings only for supported hosts. Mark delegate costs the analyzer cannot estimate as unmeasured.
3. Cover every agent-facing surface in the repository: always-loaded instruction files, rules files, skills and their files, agent definitions, docs that agents read, templates and commands that agents fill in or run, host configuration that changes what loads, and the records agents write, such as issue bodies, checkpoints, and research notes.
4. When the user names a subset, recommend and edit only within it. Read other files only to learn how the subset is invoked and what it depends on, and report problems outside the subset separately.
5. Measure surfaces outside the repository, such as user-level instructions and skills, as part of the baseline. Report them separately and never edit them. Read records stored outside the clone, such as issues and wiki pages, only with read-only commands the target allows. When you cannot, describe them from the steps that write them and state the gap.

## 3. Measure

Run the analyzer from this skill's directory; it prints to stdout:

```sh
uv run "<skill-dir>/scripts/analyze.py" <repo-root> [--exclude <glob>]... [--only <path>]... [--agent-root HOST=PATH]... [--all]
```

Pass `--exclude` for each generated path the target names. Globs match resolved paths. Detectors skip excluded files, but cost estimates still include them. Pass `--only` to limit findings to a named subset. The analyzer still scans the repository for context and costs. Default output groups repeated findings. Use `--all` for individual rows and possible test fixtures. The analyzer identifies agents from host directories and deployed links. For an undeployed source, pass a repository directory such as `--agent-root antigravity=agent-configs/agy/agents`. A mapping affects comparisons only. Resolve ambiguous definitions before comparing bodies.

A `truncates` finding identifies content the modeled host configuration would omit. A `risk` finding depends on how a model reads a file or how a skill ships.

Separate source sizes and configured estimates from observed runtime context. For an unmeasured surface, estimate bytes / 4 only when the loaded content is known. Otherwise report it as unknown. If the analyzer fails, report the error without sensitive details, continue without its findings, and state the gap. Do not repeat its checks by hand.

## 4. Break down each workflow

A workflow is one kind of request the instructions handle, such as starting work, reviewing a change, or cutting a release.

1. Read the entry skills and each workflow's skills in full. Read a reference or doc only when a finding or trace points to it. For generated files, read only the listing and the entry file, and measure the rest by size.
2. For each workflow, state its purpose and atomic invariants, marked inferred:
   - **Outcome and inputs.**
   - **Gates:** each approval or authorization, named with one term. Flag a term that names two gates, or a gate with two names.
   - **Actors:** who acts at each step, and who talks to the user.
   - **Stored workflow data:** each field the workflow writes, how often it writes it, and the step or person that reads it. Flag a field as redundant only if every reader can reconstruct the same fact when needed. Check approval snapshots, historical evidence and recovery state before recommending deletion.
3. Trace two or three requests from the target's own triggers. Cover the workflows with the most reads and record writes. Include a common simple request when it could expose avoidable work, such as drafting without publishing. Trace on one supported host, and note what differs on the others. For each trace:
   - List the files read and the step that uses each one. A read that no step uses is a finding.
   - Mark the always-loaded sections the request applies.
   - Include each delegate's start and reads, and the files outside the repository that the workflow reads.
   - Sum instruction tokens. Report reads that vary by request, such as contracts, issue bodies, source, and diffs, separately. Estimate tool calls from the instructions, one per command, read, or write.
4. Read [references/patterns.md](references/patterns.md) and match its signals against the analyzer output, the invariants, and the traces. Before proposing a change that depends on how a host loads files, read [references/hosts.md](references/hosts.md).
5. Mark script candidates. A step is a candidate when all of these hold:
   - Its logic is deterministic.
   - Its input is structured, such as files, JSON, or command output.
   - It repeats within a run, across skills, or across runs.
   - A later step uses its output.

   Keep a step in prose when it needs judgment or when a script would cost more to maintain than it saves. Drop a candidate the target's policy forbids. Before scripting a write, confirm the record has a reader.

Before shortening a procedure, ask whether a different path achieves the same result. Preserve required comparisons during brainstorming. Elsewhere, let uncertainty and consequences guide how far to investigate. Do not trade verification for fewer reads. If a user limit prevents verification, report the gap.

## 5. Settle the design with the user

Preserve settled decisions. Include keeping the current approach when a proposed change shifts work elsewhere. Invoke [brainstorm](../brainstorm/SKILL.md) with the design tree. Order rounds by dependency, and skip questions that earlier answers make moot:

1. **Structure:** entry points and routing, merges, deletions, and separating human docs from agent procedures. Group related workflows in one round. For each workflow, show its inferred invariants and two to four reconstructions built from them, including one radical option such as deleting the workflow or merging it into another. A corrected invariant reopens only that workflow's question.
2. **Placement:** what leaves the always-loaded files, and which step reads each rule with which trigger.
3. **Records and writes:** fields and records without a reader, how often each is written, and the one home for each kind of record.
4. **Scripts:** each candidate's location, language, command, output, and failure branch, proposed as patterns.md describes.
5. **Host settings:** skill visibility, delegate loading, and formatter settings.

Put behavior-preserving fixes, such as broken links, repeated text, and restated files, into the design as one batch without a question. Give each behavior-changing recommendation its own question with its estimated saving; moving a rule counts as behavior-changing. When the target states no policy on scripts, treat each script as behavior-changing.

## 6. Present the complete design

Present the design in the format that [references/report.md](references/report.md) describes. In interactive mode, wait for the user to approve the complete design. An answer to one question does not approve it.

## 7. Apply and recheck

1. Before editing any skill, including this one, preserve its current definition and affected references for comparison. Include uncommitted and untracked files. Use a revision as the baseline only if it matches the starting contents.
2. For every skill change, including routine edits, follow [evaluation.md](references/evaluation.md). Define the intended improvement, freeze the cases and expected results, and evaluate the original before editing. Use simulations unless the user requests live trials. For writing improvements, also run the [blind editorial comparison](references/evaluation.md#compare-writing-quality).
3. Apply the approved design in this session, following the target's rules for who edits which files and on which branch.
4. Rerun the analyzer and the same traces at the selected depth. Check every changed skill for regressions and score its paired trials with [evaluate.py](scripts/evaluate.py). In deep comparisons, score paired evidence before claiming a gain.
5. Put new findings in changed files into one follow-up round, and apply them only after the user approves them. Report findings elsewhere for a later run.

### Check for skill regressions

Compare each original definition with its replacement, including moved or deleted instructions. For each changed rule, identify where the new version enforces it or which approved decision changed it. Check triggers, prerequisites, delegation, ordering, permissions, outputs, recovery and failure handling. For example, changing “delegate and wait” to “delegate when convenient” weakens the rule even if both versions select the same skill.

Trace the same representative request and a case that exercises the changed rule against both versions. Reuse existing traces. Label walkthroughs as simulations. Report any missing baseline or untested behavior as a gap.

When applying the approved design, restore behavior lost through your edits and recheck it. Keep intentional changes separate. In report mode, describe the regression and proposed fix without editing.

Claim an improvement only when the target is met, every required candidate case passes against a comparable baseline and the rule comparison shows no unintended loss. Report unchanged results, failures and missing evidence separately. Limit claims to the tested cases and distinguish simulations from live results.

## 8. Review and report

Run `review-changes mode=apply` once on the accumulated change set. Give the reviewer the original definitions and approved changes. After any fixes, repeat affected checks and rescore affected trials against the original baseline. Do not commit, push, or publish without separate authorization.

Report the cost per host before and after, the change summary, the final regression check and paired results, the review results and the separate findings.
