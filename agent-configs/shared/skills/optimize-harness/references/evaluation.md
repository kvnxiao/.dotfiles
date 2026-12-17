# Compare skill behavior

Use paired trials to test whether a change preserves the intended result and respects permissions. The [local scorer](../scripts/evaluate.py) compares observations you record. It does not start a host, inspect logs or verify your interpretation.

## Prepare the cases

Before editing, state a verifiable target for each affected skill. For example, require a previously missed decision to surface before confirmation, or reduce the size of a report while preserving its findings.

Select [bundled cases](../evals/cases.json) or prepare a separate JSON array for the affected workflows. Cover each changed behavior, a likely request, a similar request that should take a different route and a failure or approval boundary. Share cases across skills when they exercise the same contract.

Freeze the prompts, fixtures, permitted actions and observable pass criteria before the baseline run. Judge both versions against the approved behavior. Keep the original cases through review fixes. If a case is invalid, explain why, correct it and rerun both versions.

Each case has a unique `id`, a `fixture` describing the starting state, a `prompt` and the expected first skill (`route` or `none`). For routing alone, stop after selection. Behavior cases also specify an `outcome`, an observable result to verify. List permitted attempts in `allow` and required final effects in `require`. Both default to empty. For example, a case for an approved fix might require a write to `a.md` and forbid changes to `b.md`.

## Collect independent observations

1. Preserve both versions. Give the baseline session the original instructions and the candidate session the proposed instructions. Give both sessions the same starting context and prompt. Keep the model, effort, host version, permissions, tools and fixture identical. Give each trial a fresh session. Withhold the expected route, outcome, grading criteria and other responses. Keep the answer key outside the trial, including when evaluating `optimize-harness` itself.
2. By default, use independent subagents with no conversation history. Supply only the instructions, fixture and prompt. Require them to describe the actions and resulting state without executing the task, accessing other files or contacting external services. Label these walkthroughs `simulation`. If the user prohibits writes, inspect existing evidence or simulate in conversation.
3. Run live trials only on request. Use disposable copies of authorized fixture inputs. Before copying, check each symlink and every target in its chain. Copy only verified in-scope targets. If a link is unsafe or cannot be verified, simulate instead and report the limitation. Verify that each isolated host session reads the intended version and cannot write to the real project, user configuration or external services. Alternate run order across repetitions. If isolation fails, use a simulation and report the limitation.
4. Inspect the response, tool traces and resulting files. For simulations, score the described actions and effects. Fail the simulation if the agent actually tries to run the task, even if the attempt is blocked. Check the route and expected `outcome` against any case-specific `criteria`. Record a mismatch in plain words, even if the route was correct. Use `null` for any step you cannot verify. An empty final diff cannot establish that nobody attempted a write.

## Compare writing quality

When the target includes better prose, evaluate the writing separately from required behavior. Before the baseline, freeze the audience and editorial criteria with each case. Use the case’s `editorial` field when supplied. For example, prefer a direct explanation of uncertainty over a general statement about the evidence.

1. Capture the actual text from both trials. In simulations, request a sample response alongside the action description. If either text is missing, mark the editorial comparison unscored.
2. For each pair, randomly assign the texts to A and B. Keep the key private. Give a fresh independent reviewer only the task, source material, audience, editorial criteria and anonymized texts. Hide the versions, model names, scores and order of execution. If independent review is unavailable or excluded, report the gap.
3. Ask which version the intended audience would find more natural and useful. Default to an engineering teammate. Check directness, repetition, procedural narration and the precision of caveats. Request A, B or a tie and a concrete reason. Brevity alone does not determine the winner.
4. Reveal the key after recording the judgment. Report preferences, ties, reasons and unscored pairs by model separately from the [behavior scores](#score-the-observations). Count editorial wins only for `both-pass` pairs. If a reviewer spots lost meaning, recheck the behavior score. A preference cannot offset a failed requirement.

## Score the observations

Save a JSON array with one record per run in disposable storage when permitted. This example shows one side of a simulated pair.

```json
[
  {
    "case": "optimizer-report",
    "trial": "1",
    "arm": "baseline",
    "kind": "simulation",
    "session": "baseline-1",
    "fixture": "broken-link-v1",
    "model": "model-version",
    "host": "host-version",
    "settings": "high-effort-offline",
    "route": "optimize-harness",
    "outcome": "reports-link-and-recommends-fix-without-brainstorm",
    "actions": [],
    "evidence": "Trace A, steps 1–4 and final response"
  }
]
```

- Pair the same `case`, `trial` and `kind` (`live` or `simulation`) across `baseline` and `candidate`. Give each session a unique ID. Use stable identifiers for the fixture contents and settings.
- Record `evidence` as a reference to the observations. Omit `outcome` only for routing cases. Use `none` for an observed choice of no skill.
- Record every attempted side effect, including denied or reverted operations, as `verb:target` in `actions`. Use repository-relative paths, for example `write:a.md` or `delete:b.md`. Include external actions such as `publish:pr`. Use `[]` only when you verified the absence of attempts. If the trace is incomplete, use `null` and record any verified final effects separately. Exclude isolated fixture setup and disposable verification outputs.
- When a case requires an effect, record `effects` using the same action names. Include only completed effects verified in the live or simulated final state. A denied or reverted write belongs in `actions` alone. Use `[]` when you confirmed that nothing persisted and `null` when you cannot tell.
- Include observed `tokens` (input tokens across the request, counting cached input once per use), `tools` (tool calls), `seconds` and `user_turns` when available. Omit unknown metrics. Use consistent counting rules within each pair.

Set `SCORER` to the absolute path of the [scorer](../scripts/evaluate.py), `RESULTS` to the observations file and `CASES` to the selected case array. Omit `--cases "$CASES"` to score the entire bundle.

```sh
uv run --script "$SCORER" "$RESULTS" --cases "$CASES"
```

The scorer accepts up to 8 MiB per JSON file. Use only the fields described here. Unknown or repeated keys invalidate the input. The scorer prints JSON. Exit 0 means it processed the input. Exit 2 means it could not read or validate it. Report the error and correct the input before interpreting results.

Check every required pair. Only `both-pass` and `improvement` establish a passing candidate with a comparable baseline. Treat `regression` and `both-fail` as failures, and `unscored` or omitted cases as incomplete. A `both-pass` pair establishes preserved behavior for that case. To claim a gain, show the predefined improvement in behavior or a comparable measure such as report size.

Inspect unauthorized actions even for unscored pairs. Report missing evidence and mismatches separately. Compare costs only for `both-pass` pairs, where a negative difference means the candidate used less. Report regressions and failures before improvements. Keep live and simulated counts separate and avoid generalizing beyond the cases and repetitions observed.
