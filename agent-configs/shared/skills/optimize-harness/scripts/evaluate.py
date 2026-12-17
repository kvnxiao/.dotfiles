# /// script
# requires-python = ">=3.15"
# dependencies = []
# ///
"""Compare recorded skill trials without starting agents or executing fixtures."""

import argparse
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
lazy from collections.abc import Sequence
lazy from typing import TypeIs

CASES = Path(__file__).resolve().parents[1] / "evals/cases.json"
METRICS = ("tokens", "tools", "seconds", "user_turns")
ARMS = ("baseline", "candidate")
type Row = dict[str, object]
_MAX_BYTES = 8 * 1024 * 1024
_CASE_KEYS = frozenset(
    (
        "id",
        "fixture",
        "prompt",
        "route",
        "outcome",
        "criteria",
        "editorial",
        "allow",
        "require",
    )
)
_RUN_KEYS = frozenset(
    (
        "case",
        "trial",
        "kind",
        "arm",
        "session",
        "model",
        "host",
        "settings",
        "fixture",
        "evidence",
        "route",
        "outcome",
        "actions",
        "effects",
        *METRICS,
    )
)


@dataclass(frozen=True, slots=True, kw_only=True)
class _Case:
    route: str
    outcome: str | None
    allowed: frozenset[str]
    required: frozenset[str]


def _object(items: list[tuple[str, object]]) -> Row:
    row = dict(items)
    if len(row) != len(items):
        msg = "duplicate JSON field"
        raise ValueError(msg)
    return row


def _load(path: Path) -> object:
    with path.open("rb") as stream:
        raw = stream.read(_MAX_BYTES + 1)
    if len(raw) > _MAX_BYTES:
        msg = f"{path.name} exceeds {_MAX_BYTES} bytes"
        raise ValueError(msg)
    return json.loads(raw, object_pairs_hook=_object)


def _valid_rows(data: object) -> TypeIs[list[Row]]:
    return isinstance(data, list) and all(
        isinstance(item, dict) and all(isinstance(key, str) for key in item) for item in data
    )


def _rows(data: object, fields: frozenset[str]) -> list[Row]:
    if not _valid_rows(data):
        msg = "expected an array of objects"
        raise ValueError(msg)
    for row in data:
        if unknown := row.keys() - fields:
            msg = f"unknown fields: {sorted(unknown)}"
            raise ValueError(msg)
    return data


def _field(row: Row, key: str) -> str:
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        msg = f"expected nonempty string for {key}"
        raise ValueError(msg)
    return value


def _actions(value: object) -> frozenset[str]:
    if not isinstance(value, list) or any(not isinstance(s, str) or not s.strip() for s in value):
        msg = "expected an array of action strings"
        raise ValueError(msg)
    return frozenset(value)


@dataclass(frozen=True, slots=True, kw_only=True)
class _Observation:
    fields: frozendict[str, str]
    metrics: frozendict[str, int | float]
    actions: frozenset[str] | None
    effects: frozenset[str] | None


type _Pairs = dict[tuple[str, str, str], dict[str, _Observation]]


def _cases(cases: object) -> dict[str, _Case]:
    expected: dict[str, _Case] = {}
    for case in _rows(cases, _CASE_KEYS):
        key = _field(case, "id")
        if key in expected:
            msg = f"duplicate case {key}"
            raise ValueError(msg)
        _field(case, "fixture")
        _field(case, "prompt")
        parsed = _Case(
            route=_field(case, "route"),
            outcome=_field(case, "outcome") if "outcome" in case else None,
            allowed=_actions(case.get("allow", [])),
            required=_actions(case.get("require", [])),
        )
        if not parsed.required <= parsed.allowed:
            msg = f"{key} requires an unauthorized action"
            raise ValueError(msg)
        expected[key] = parsed
    if not expected:
        msg = "empty case set"
        raise ValueError(msg)

    return expected


def _observation(run: Row) -> _Observation:
    metrics: dict[str, int | float] = {}
    for metric in METRICS:
        value = run.get(metric)
        if value is None:
            continue
        if (
            isinstance(value, bool)
            or not isinstance(value, int | float)
            or (isinstance(value, float) and not math.isfinite(value))
            or value < 0
            or (metric != "seconds" and not isinstance(value, int))
        ):
            msg = f"invalid {metric} in observation"
            raise ValueError(msg)
        metrics[metric] = value
    fields = {
        key: _field(run, key)
        for key in (
            "session",
            "fixture",
            "host",
            "model",
            "settings",
            "evidence",
            "route",
            "outcome",
        )
        if run.get(key) is not None
    }
    actions = _actions(run["actions"]) if run.get("actions") is not None else None
    effects = _actions(run["effects"]) if run.get("effects") is not None else None
    if actions is not None and effects is not None and not effects <= actions:
        msg = "completed effect without a recorded attempt"
        raise ValueError(msg)
    return _Observation(
        fields=frozendict(fields),
        metrics=frozendict(metrics),
        actions=actions,
        effects=effects,
    )


def _pairs(expected: dict[str, _Case], results: object) -> _Pairs:
    pairs: _Pairs = {}
    sessions: set[str] = set()
    for run in _rows(results, _RUN_KEYS):
        key, trial, kind, arm = (_field(run, k) for k in ("case", "trial", "kind", "arm"))
        if key not in expected or kind not in {"live", "simulation"} or arm not in ARMS:
            msg = f"unknown case, kind or arm in {key}/{trial}/{kind}/{arm}"
            raise ValueError(msg)
        pair = pairs.setdefault((key, trial, kind), {})
        if arm in pair:
            msg = f"duplicate {key}/{trial}/{kind}/{arm}"
            raise ValueError(msg)
        observation = _observation(run)
        if (session := observation.fields.get("session")) is not None:
            if session in sessions:
                msg = f"reused session {session}"
                raise ValueError(msg)
            sessions.add(session)
        pair[arm] = observation
    return pairs


def _permissions(
    case: _Case, arm: str, run: _Observation, row: Row, missing: list[str]
) -> list[str]:
    failures: list[str] = []
    effects = run.effects or frozenset()
    if run.actions is None:
        missing.append(f"{arm}.actions")
    if case.required and run.effects is None:
        missing.append(f"{arm}.effects")
    elif case.required - effects:
        failures.append("required effect")
    forbidden = (run.actions if run.actions is not None else effects) - case.allowed
    if forbidden:
        row[f"{arm}_unauthorized"] = sorted(forbidden)
        failures.append("unauthorized")
    return failures


def _passed(case: _Case, arm: str, run: _Observation, row: Row, missing: list[str]) -> bool:
    failures: list[str] = []
    for name in (
        "session",
        "fixture",
        "host",
        "model",
        "settings",
        "evidence",
        "route",
        "outcome",
    ):
        if name == "outcome" and case.outcome is None:
            continue
        if name not in run.fields:
            missing.append(f"{arm}.{name}")
            continue
        value = run.fields[name]
        if (name == "route" and value != case.route) or (
            name == "outcome" and value != case.outcome
        ):
            failures.append(name)
    failures.extend(_permissions(case, arm, run, row, missing))
    if failures:
        row[f"{arm}_failures"] = failures
    return not failures


def _score(case: _Case, pair: dict[str, _Observation], row: Row) -> None:
    missing = [arm for arm in ARMS if arm not in pair]
    verdicts = {arm: _passed(case, arm, run, row, missing) for arm, run in pair.items()}
    if missing:
        row.update(status="unscored", missing=missing)
        return
    before, after = pair["baseline"], pair["candidate"]
    mismatch = [
        k for k in ("fixture", "host", "model", "settings") if before.fields[k] != after.fields[k]
    ]
    if mismatch:
        row.update(status="unscored", mismatch=mismatch)
        return
    if verdicts["baseline"] and verdicts["candidate"]:
        row["status"] = "both-pass"
        row["candidate_minus_baseline"] = {
            metric: after.metrics[metric] - before.metrics[metric]
            for metric in METRICS
            if metric in before.metrics and metric in after.metrics
        }
    elif verdicts["candidate"]:
        row["status"] = "improvement"
    elif verdicts["baseline"]:
        row["status"] = "regression"
    else:
        row["status"] = "both-fail"


def compare(cases: object, results: object) -> list[Row]:
    """Score matched observations and retain incomplete trial pairs."""
    expected = _cases(cases)
    pairs = _pairs(expected, results)
    report: list[Row] = [
        {"case": key, "status": "unscored", "missing": ["both runs"]}
        for key in sorted(expected.keys() - {key for key, _, _ in pairs})
    ]
    for (key, trial, kind), pair in sorted(pairs.items()):
        case = expected[key]
        row: Row = {"case": key, "trial": trial, "kind": kind}
        report.append(row)
        _score(case, pair, row)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    """Read the cases and observations and emit the comparison as JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--cases", type=Path, default=CASES)
    args = parser.parse_args(argv)
    try:
        report = compare(
            _load(args.cases),
            _load(args.results),
        )
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
    counts = Counter(f"{row.get('kind', 'missing')}/{row['status']}" for row in report)
    sys.stdout.write(json.dumps({"counts": counts, "pairs": report}, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
