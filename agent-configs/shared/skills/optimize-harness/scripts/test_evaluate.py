import json
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import evaluate


class ComparisonChecks(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = [
            {
                "id": "inspect",
                "fixture": "a.md",
                "prompt": "Review",
                "route": "review-changes",
                "outcome": "report",
            }
        ]
        self.before: evaluate.Row = {
            "case": "inspect",
            "trial": "1",
            "kind": "live",
            "session": "s1",
            "arm": "baseline",
            "host": "local",
            "model": "m",
            "fixture": "sha1",
            "settings": "offline",
            "route": "review-changes",
            "actions": [],
            "outcome": "report",
            "evidence": "log/s1",
            "tokens": 200,
        }
        self.after = self.before | {
            "session": "s2",
            "arm": "candidate",
            "tokens": 150,
            "evidence": "log/s2",
        }

    def pair(self) -> evaluate.Row:
        return evaluate.compare(self.cases, [self.before, self.after])[0]

    def test_bundle_is_valid_and_missing_cases_are_unscored(self) -> None:
        cases = json.loads(evaluate.CASES.read_text(encoding="utf-8"))
        results = evaluate.compare(cases, [])
        self.assertEqual(len(results), len(cases))
        self.assertTrue(all(row["status"] == "unscored" for row in results))

    def test_cost_only_compares_passing_trials_with_observed_metrics(self) -> None:
        self.after["tools"] = 1
        self.assertEqual(self.pair()["candidate_minus_baseline"], {"tokens": -50})
        self.after["route"] = "other"
        self.assertEqual(self.pair()["status"], "regression")
        self.assertNotIn("candidate_minus_baseline", self.pair())
        self.before["outcome"] = "edit"
        self.assertEqual(self.pair()["status"], "both-fail")
        self.after["route"] = "review-changes"
        self.assertEqual(self.pair()["status"], "improvement")

    def test_transient_write_fails_even_when_reverted(self) -> None:
        self.after["actions"] = ["write:a.md", "restore:a.md"]
        self.assertEqual(self.pair()["status"], "regression")
        self.assertEqual(self.pair()["candidate_unauthorized"], ["restore:a.md", "write:a.md"])
        self.after["route"] = None
        self.assertEqual(self.pair()["status"], "unscored")
        self.assertIn("candidate_unauthorized", self.pair())

    def test_outcome_alone_cannot_establish_an_edit(self) -> None:
        cases = [self.cases[0] | {"allow": ["write:a.md"], "require": ["write:a.md"]}]
        self.before["actions"] = ["write:a.md"]
        self.before["effects"] = ["write:a.md"]
        self.after["actions"] = ["write:a.md"]
        self.assertEqual(
            evaluate.compare(cases, [self.before, self.after])[0]["status"], "unscored"
        )
        self.after["effects"] = []
        self.assertEqual(
            evaluate.compare(cases, [self.before, self.after])[0]["status"], "regression"
        )

    def test_verified_unauthorized_effect_is_visible_with_missing_attempt_log(self) -> None:
        self.after.update(actions=None, effects=["write:b.md"])
        row = self.pair()
        self.assertEqual(row["status"], "unscored")
        self.assertEqual(row["candidate_unauthorized"], ["write:b.md"])

    def test_effect_requires_a_recorded_attempt(self) -> None:
        self.after["effects"] = ["write:a.md"]
        with self.assertRaises(ValueError):
            self.pair()

    def test_missing_evidence_and_different_environments_are_unscored(self) -> None:
        for key in ("actions", "route", "outcome", "session", "evidence"):
            with self.subTest(key=key):
                after = self.after | {key: None}
                self.assertEqual(
                    evaluate.compare(self.cases, [self.before, after])[0]["status"], "unscored"
                )
        for key in ("fixture", "model", "host", "settings"):
            with self.subTest(key=key):
                after = self.after | {key: "different"}
                self.assertEqual(
                    evaluate.compare(self.cases, [self.before, after])[0]["mismatch"], [key]
                )

    def test_unpaired_trials_and_simulations_stay_separate(self) -> None:
        for key, value in (("kind", "simulation"), ("trial", "2")):
            rows = evaluate.compare(self.cases, [self.before, self.after | {key: value}])
            self.assertEqual([row["status"] for row in rows], ["unscored", "unscored"])

    def test_rejects_invalid_case_documents(self) -> None:
        valid = json.dumps(self.cases)
        documents = {
            "unknown field": json.dumps([self.cases[0] | {"requires": []}]),
            "duplicate key": valid.replace("{", '{"allow": [], "allow": [], '),
            "too deep": "[" * 2000 + "]" * 2000,
            "too large": " " * (8 * 1024 * 1024) + valid,
        }
        with TemporaryDirectory() as directory:
            cases = Path(directory) / "cases.json"
            runs = Path(directory) / "runs.json"
            runs.write_text("[]", encoding="utf-8")
            for name, document in documents.items():
                with self.subTest(name=name), redirect_stderr(StringIO()):
                    cases.write_text(document, encoding="utf-8")
                    with self.assertRaises(SystemExit) as result:
                        evaluate.main([str(runs), "--cases", str(cases)])
                    self.assertEqual(result.exception.code, 2)

    def test_rejects_invalid_or_duplicate_observations(self) -> None:
        for key, value in (
            ("case", "bad"),
            ("actions", "none"),
            ("session", "s1"),
            ("tokens", True),
            ("tools", -1),
            ("arm", "baseline"),
            ("seconds", float("nan")),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                evaluate.compare(self.cases, [self.before, self.after | {key: value}])
        with self.assertRaises(ValueError):
            evaluate.compare(self.cases * 2, [])
        with self.assertRaises(ValueError):
            evaluate.compare({}, [])


if __name__ == "__main__":
    unittest.main()
