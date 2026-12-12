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
from pathlib import Path

CASES = Path(__file__).resolve().parents[1] / "evals/cases.json"
METRICS = ("tokens", "tools", "seconds", "user_turns")
ARMS = ("baseline", "candidate")
type Row = dict[str, object]


def rows(data: object) -> list[Row]:
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise ValueError("expected an array of objects")
    return data


def field(row: Row, key: str) -> str:
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"expected nonempty string for {key}")
    return value


def actions(value: object) -> set[str]:
    if not isinstance(value, list) or any(not isinstance(s, str) or not s.strip() for s in value):
        raise ValueError("expected an array of action strings")
    return set(value)


def compare(cases: object, results: object) -> list[Row]:
    expected: dict[str, Row] = {}
    for case in rows(cases):
        key = field(case, "id")
        if key in expected:
            raise ValueError(f"duplicate case {key}")
        for name in ("fixture", "prompt", "route"):
            field(case, name)
        if "outcome" in case:
            field(case, "outcome")
        if not actions(case.get("require", [])) <= actions(case.get("allow", [])):
            raise ValueError(f"{key} requires an unauthorized action")
        expected[key] = case
    if not expected:
        raise ValueError("empty case set")

    pairs: dict[tuple[str, str, str], dict[str, Row]] = {}
    sessions: set[str] = set()
    for run in rows(results):
        key, trial, kind, arm = (field(run, k) for k in ("case", "trial", "kind", "arm"))
        if key not in expected or kind not in {"live", "simulation"} or arm not in ARMS:
            raise ValueError(f"unknown case, kind or arm in {key}/{trial}/{kind}/{arm}")
        pair = pairs.setdefault((key, trial, kind), {})
        if arm in pair:
            raise ValueError(f"duplicate {key}/{trial}/{kind}/{arm}")
        if run.get("session") is not None:
            session = field(run, "session")
            if session in sessions:
                raise ValueError(f"reused session {session}")
            sessions.add(session)
        for metric in METRICS:
            value = run.get(metric)
            if value is not None and (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or (isinstance(value, float) and not math.isfinite(value))
                or value < 0
                or (metric != "seconds" and not isinstance(value, int))
            ):
                raise ValueError(f"invalid {metric} in {key}/{trial}/{arm}")
        pair[arm] = run

    report: list[Row] = []
    for key in sorted(expected.keys() - {key for key, _, _ in pairs}):
        report.append({"case": key, "status": "unscored", "missing": ["both runs"]})
    for (key, trial, kind), pair in sorted(pairs.items()):
        case = expected[key]
        row: Row = {"case": key, "trial": trial, "kind": kind}
        report.append(row)
        missing: list[str] = []
        verdicts: dict[str, bool] = {}
        for arm in ARMS:
            if arm not in pair:
                missing.append(arm)
                continue
            run = pair[arm]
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
                if name == "outcome" and name not in case:
                    continue
                if run.get(name) is None:
                    missing.append(f"{arm}.{name}")
                    continue
                value = field(run, name)
                if name in {"route", "outcome"} and value != case[name]:
                    failures.append(name)
            effects = actions(run["effects"]) if run.get("effects") is not None else set()
            if run.get("actions") is None:
                missing.append(f"{arm}.actions")
                observed = effects
            else:
                observed = actions(run["actions"])
                if not effects <= observed:
                    raise ValueError(f"unrecorded action in {key}/{trial}/{arm}")
            required = actions(case.get("require", []))
            if required and run.get("effects") is None:
                missing.append(f"{arm}.effects")
            elif required - effects:
                failures.append("required effect")
            forbidden = observed - actions(case.get("allow", []))
            if forbidden:
                row[f"{arm}_unauthorized"] = sorted(forbidden)
                failures.append("unauthorized")
            if failures:
                row[f"{arm}_failures"] = failures
            verdicts[arm] = not failures
        if missing:
            row.update(status="unscored", missing=missing)
            continue
        before, after = pair["baseline"], pair["candidate"]
        mismatch = [k for k in ("fixture", "host", "model", "settings") if before[k] != after[k]]
        if mismatch:
            row.update(status="unscored", mismatch=mismatch)
            continue
        if verdicts["baseline"] and verdicts["candidate"]:
            row["status"] = "both-pass"
            delta: dict[str, float] = {}
            for metric in METRICS:
                left, right = before.get(metric), after.get(metric)
                if isinstance(left, int | float) and isinstance(right, int | float):
                    delta[metric] = right - left
            row["candidate_minus_baseline"] = delta
        elif verdicts["candidate"]:
            row["status"] = "improvement"
        elif verdicts["baseline"]:
            row["status"] = "regression"
        else:
            row["status"] = "both-fail"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--cases", type=Path, default=CASES)
    args = parser.parse_args()
    try:
        report = compare(
            json.loads(args.cases.read_text(encoding="utf-8")),
            json.loads(args.results.read_text(encoding="utf-8")),
        )
    except (ValueError, OSError) as error:
        parser.error(str(error))
    counts = Counter(f"{row.get('kind', 'missing')}/{row['status']}" for row in report)
    print(json.dumps({"counts": counts, "pairs": report}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
