import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import analyze


class HostChecks(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / "repo"
        (self.repo / ".git").mkdir(parents=True)
        home = patch.object(analyze, "HOME", self.root / "home")
        home.start()
        self.addCleanup(home.stop)
        self.enterContext(patch.dict(os.environ, {"CODEX_HOME": str(self.root / "home/.codex")}))

    def write(self, relative: str, text: str) -> Path:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_analysis(self) -> analyze.Analysis:
        result = analyze.Analysis(self.repo, [], [])
        result.walk()
        result.antigravity()
        return result

    def test_codex_charges_only_retained_bytes_to_sessions_and_roles(self) -> None:
        self.write(".codex/config.toml", "project_doc_max_bytes = 5\n")
        self.write("AGENTS.md", "abcd猫" + "x" * 100)
        self.write(".codex/agents/a.toml", 'name="a"\ndeveloper_instructions="role"\n')
        result = analyze.Analysis(self.repo, [], [])
        result.codex()
        self.assertEqual(sum(size for _, _, size in result.always["codex"]), 4)
        self.assertEqual(result.delegates[0][2], 8)
        self.assertIn("truncates", [level for level, _, _ in result.limits])

    def test_codex_resolves_disabled_paths_and_role_overrides(self) -> None:
        for name in ("off", "role", "on"):
            self.write(
                f".agents/skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: Test\n---\n"
            )
        self.write(
            ".codex/config.toml",
            f'[[skills.config]]\npath="{self.repo.as_posix()}/.agents/skills/off/SKILL.md"\nenabled=false\n',
        )
        self.write(
            ".codex/agents/a.toml",
            f'name="a"\ndeveloper_instructions="role"\n[[skills.config]]\npath="{self.repo.as_posix()}/.agents/skills/role/SKILL.md"\nenabled=false\n',
        )
        result = analyze.Analysis(self.repo, [], [])
        result.codex()
        listing = result.listing["codex"]["skills"]
        self.assertEqual([name for name, _, _ in listing], ["on", "role"])
        self.assertEqual(result.delegates[0][2], 4 + listing[0][1])

    def test_deployed_link_identifies_nonstandard_agent_source(self) -> None:
        path = self.write(
            "custom/agents/demo.md", "---\nname: demo\ndescription: Read\n---\nRun.\n"
        )
        link = self.repo / ".agents/agents/demo.md"
        link.parent.mkdir(parents=True)
        link.symlink_to(path)
        result = self.run_analysis()
        self.assertEqual([agent.host for agent in result.agents], ["antigravity"])

    def test_ambiguous_host_does_not_claim_matching_bodies(self) -> None:
        for directory in (".claude", "nested/.claude"):
            self.write(
                f"{directory}/agents/demo.md", "---\nname: demo\ndescription: Read\n---\nRun.\n"
            )
        result = self.run_analysis()
        self.assertIn("ambiguous", "\n".join(analyze.delegates_across(result)))

    def test_nested_examples_are_not_claude_or_gemini_definitions(self) -> None:
        body = "---\nname: demo\ndescription: Read\n---\nRun.\n"
        for host in ("claude", "gemini"):
            self.write(f".{host}/agents/demo.md", body)
            self.write(f".{host}/agents/demo/agent.md", body)
        result = self.run_analysis()
        self.assertEqual(sorted(ag.host for ag in result.agents), ["claude", "gemini"])
        self.assertEqual(len(result.agent_sources), 4)

    def test_nested_antigravity_source_in_an_undeployed_tree(self) -> None:
        self.write(
            ".gemini/config/agents/demo/agent.md", "---\nname: demo\ndescription: Read\n---\nRun.\n"
        )
        result = self.run_analysis()
        self.assertEqual([agent.host for agent in result.agents], ["antigravity"])
        self.assertEqual(result.listing["antigravity"]["agents"], [])

    def test_unresolved_sources_can_be_mapped_without_changing_host_costs(self) -> None:
        self.write("custom/agents/demo.md", "---\nname: demo\ndescription: Read\n---\nRun.\n")
        self.assertIn(
            "unresolved source custom/agents",
            "\n".join(analyze.delegates_across(self.run_analysis())),
        )
        output = io.StringIO()
        with (
            patch(
                "sys.argv", ["analyze.py", str(self.repo), "--agent-root", "gemini=custom/agents"]
            ),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(analyze.main(), 0)
        self.assertIn("agent definitions for gemini only", output.getvalue())
        self.assertNotIn("unresolved source", output.getvalue())
        with (
            patch("sys.argv", ["analyze.py", str(self.repo), "--agent-root", "gemini=.."]),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit),
        ):
            analyze.main()

    def test_unknown_agents_retain_structural_findings_and_no_host_cost(self) -> None:
        sentence = (
            "Review all file changes and report each failure before making any additional edits."
        )
        self.write(
            "custom/agents/demo.md",
            f"---\nname: demo\ndescription: Read\n---\n[Bad](missing.md)\n\n{sentence}\n",
        )
        self.write(
            "custom/agents/other.toml", f'name = "other"\ndeveloper_instructions = "{sentence}"\n'
        )
        self.write("test_config.py", 'path = ".codex/agents/missing.toml"\n')
        result = self.run_analysis()
        self.assertEqual(result.agents, [])
        for limit in (0, 30):
            result.max_rows = limit
            output = "\n".join(analyze.report(result))
            self.assertIn("missing.md  (missing file)", output)
            self.assertIn(sentence, output)
            self.assertIn("test_config.py", output)

    def test_mapped_agent_directory_excludes_nested_skills(self) -> None:
        self.write("custom/agents/demo.md", "---\nname: demo\ndescription: Read\n---\nRun.\n")
        self.write(
            "custom/agents/skills/tool/SKILL.md",
            "---\nname: demo\ndescription: Tool\n---\nBuild.\n",
        )
        output = io.StringIO()
        with (
            patch(
                "sys.argv", ["analyze.py", str(self.repo), "--agent-root", "claude=custom/agents"]
            ),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(analyze.main(), 0)
        self.assertIn("agent definitions for claude only", output.getvalue())

    def test_relative_codex_selector_does_not_depend_on_invocation_directory(self) -> None:
        settings: analyze.Meta = {"config": [{"path": "SKILL.md", "enabled": False}]}
        self.assertTrue(analyze.codex_enabled(settings, "demo", Path.cwd() / "SKILL.md"))

    def test_groups_preserve_examples_and_full_rows(self) -> None:
        one = "Review all file changes and report each failure before making any additional edits."
        two = "Check all the relevant tests again after completing the fixes for each task."
        self.write("a/SKILL.md", f"[one](../b/one.md)\n[two](../b/two.md)\n\n{one}\n\n{two}\n")
        self.write("b/SKILL.md", f"{one}\n\n{two}\n")
        self.write("b/one.md", "first")
        self.write("b/two.md", "second")
        result = self.run_analysis()
        grouped = "\n".join(analyze.report(result))
        self.assertIn("2x a/SKILL.md:1 -> b/one.md", grouped)
        self.assertIn("2x 2 files", grouped)
        result.max_rows = 0
        full = "\n".join(analyze.report(result))
        self.assertIn("a/SKILL.md:2  -> b/two.md", full)
        self.assertIn(one, full)
        self.assertIn(two, full)

    def test_last_matching_name_or_path_controls_the_listing(self) -> None:
        path = self.write(
            ".agents/skills/demo/SKILL.md", "---\nname: demo\ndescription: Test\n---\n"
        )
        settings: analyze.Meta = {
            "config": [
                {"name": "demo", "enabled": False},
                {"path": path.as_posix(), "enabled": True},
            ]
        }
        self.assertTrue(analyze.codex_enabled(settings, "demo", path))
        self.assertFalse(analyze.codex_enabled(settings, "demo", path.parent / "other.md"))
        self.assertFalse(analyze.codex_enabled({"include_instructions": False}, "demo", path))

    def test_commented_triggers_load(self) -> None:
        for index, value in enumerate(
            ["always_on # apply everywhere", '"always_on" # apply everywhere']
        ):
            path = self.write(
                f".agents/rules/rule-{index}.md",
                f"---\ntrigger: {value}\n---\nUse stable defaults.\n",
            )
            result = self.run_analysis()
            self.assertIn(path, [p for p, _, _ in result.always["antigravity"]])
            self.assertEqual(result.limits, [])

    def test_description_comment_is_not_invalid_yaml(self) -> None:
        self.write(
            ".agents/skills/demo/SKILL.md",
            "---\nname: demo\ndescription: Read files # note: local only\n---\nRead files.\n",
        )
        result = self.run_analysis()
        self.assertEqual([name for name, _, _ in result.listing["antigravity"]["skills"]], ["demo"])
        self.assertEqual(result.limits, [])
        self.assertEqual(next(iter(result.skills.values())).description, "Read files")

    def test_agent_only_configuration_is_discovered(self) -> None:
        self.write(
            ".agents/agents/researcher.md",
            "---\nname: researcher\ndescription: Research facts.\n---\nResearch facts.\n",
        )
        result = self.run_analysis()
        self.assertEqual(
            [name for name, _, _ in result.listing["antigravity"]["agents"]], ["researcher"]
        )

    def test_legacy_rules_are_discovered(self) -> None:
        path = self.write(
            ".agent/rules/legacy.md", "---\ntrigger: always_on\n---\nUse stable defaults.\n"
        )
        result = self.run_analysis()
        self.assertIn(path, [p for p, _, _ in result.always["antigravity"]])

    def test_every_trigger_checks_expanded_size_without_loading_conditional_rules(self) -> None:
        for trigger in ["always_on", "glob", "manual", "model_decision"]:
            with self.subTest(trigger=trigger):
                path = self.write(
                    f".agents/rules/{trigger}.md",
                    f'---\ntrigger: {trigger}\nglobs: "*.py"\ndescription: Read this rule.\n---\n'
                    + f"@[Details](../../{trigger}.txt)\n",
                )
                included = self.write(f"{trigger}.txt", "x" * 25_000)
                result = self.run_analysis()
                self.assertTrue(
                    any(
                        trigger + ".md" in message and "24000" in message
                        for _, _, message in result.limits
                    ),
                    result.limits,
                )
                loaded = [p.resolve() for p, _, _ in result.always["antigravity"] if p]
                if trigger == "always_on":
                    self.assertIn(path, loaded)
                    self.assertIn(included, loaded)
                else:
                    self.assertNotIn(path, loaded)
                    self.assertNotIn(included, loaded)

    def test_actual_yaml_hazards_remain_errors(self) -> None:
        for value in ["Read files: local only", "@files", "Read files # comment\n  continued"]:
            with self.subTest(value=value):
                self.assertTrue(
                    any(
                        fatal
                        for fatal, _ in analyze.yaml_hazards(f"---\ndescription: {value}\n---\n")
                    )
                )

    def test_quoted_hash_and_block_scalar_content_are_preserved(self) -> None:
        for text in [
            '---\ndescription: "Read # files: locally" # note\n---\n',
            "---\ndescription: |\n  Read # files: locally\n---\n",
        ]:
            with self.subTest(text=text):
                meta, _ = analyze.frontmatter(text)
                self.assertEqual(meta["description"], "Read # files: locally")
                self.assertEqual(analyze.yaml_hazards(text), [])

    def test_multiline_quoted_scalar_preserves_hash(self) -> None:
        meta, _ = analyze.frontmatter('---\ndescription: "Read\n  # files carefully."\n---\n')
        self.assertEqual(meta["description"], "Read # files carefully.")

    def test_quoted_block_list_item_preserves_hash(self) -> None:
        meta, _ = analyze.frontmatter('---\nskills:\n  - "name # suffix" # note\n---\n')
        self.assertEqual(meta["skills"], ["name # suffix"])


class DelegateComparisonChecks(unittest.TestCase):
    def test_reports_first_difference_in_normalized_agent_bodies(self) -> None:
        cases = [
            ("abc", "xbc", 'researcher: claude and codex bodies differ at char 0: "abc" vs "xbc"'),
            ("ab", "abc", 'researcher: claude and codex bodies differ at char 2: "" vs "c"'),
            ("abc", "ab", 'researcher: claude and codex bodies differ at char 2: "c" vs ""'),
            ("", "a", 'researcher: claude and codex bodies differ at char 0: "" vs "a"'),
            ("a", "", 'researcher: claude and codex bodies differ at char 0: "a" vs ""'),
            ("猫犬", "猫鳥", 'researcher: claude and codex bodies differ at char 1: "犬" vs "鳥"'),
            ("**Read**   files.", "Read files.", "bodies match across hosts"),
        ]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for left, right, expected in cases:
                with self.subTest(left=left, right=right):
                    result = analyze.Analysis(root, [], [])
                    result.agents = [
                        analyze.Agent("claude", "researcher", root / "claude.md", "", left, {}),
                        analyze.Agent("codex", "researcher", root / "codex.toml", "", right, {}),
                    ]
                    self.assertEqual(analyze.delegates_across(result), [expected])


if __name__ == "__main__":
    unittest.main()
