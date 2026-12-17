import re
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt  # ty: ignore[unresolved-import]

CONFIGS = Path(__file__).resolve().parents[1]
SKILLS = CONFIGS / "shared/skills"


class PortabilityTests(unittest.TestCase):
    def test_instructions_do_not_pin_a_personal_installation(self) -> None:
        personal = re.compile(
            r"(?:~|\$\{?(?:HOME|CODEX_HOME|USERPROFILE)\}?|%USERPROFILE%)[/\\]"
            r"|(?i:\b[a-z]:[/\\]+users[/\\]+)"
            r"|(?<![\w./:-])/(?:Users|home)/[^/\s]+/"
        )
        for path in [*SKILLS.rglob("*.md"), *CONFIGS.glob("*/agents/*.*")]:
            if path == SKILLS / "optimize-harness/references/hosts.md":
                continue
            with self.subTest(path=path.relative_to(CONFIGS)):
                self.assertNotRegex(path.read_text(encoding="utf-8"), personal)

    def test_agent_contracts_ship_with_the_skills(self) -> None:
        contracts = {
            "codebase-scanner": "summarize-codebase/references/scanner.md",
            "cold-prose-reader": "audit-prose/references/cold-prose-reader.md",
            "implementer": "implement-spec-plan/references/implementer.md",
            "reviewer": "review-changes/references/review-execution.md",
            "reviewer-deep": "review-changes/references/review-execution.md",
            "spec-researcher": "write-spec/references/research.md",
        }
        for host, extension in (("codex", "toml"), ("claude-code", "md"), ("agy", "md")):
            directory = CONFIGS / host / "agents"
            self.assertEqual({p.stem for p in directory.glob(f"*.{extension}")}, set(contracts))
            for role, contract in contracts.items():
                with self.subTest(host=host, role=role):
                    text = (directory / f"{role}.{extension}").read_text(encoding="utf-8")
                    if extension == "toml":
                        text = tomllib.loads(text)["developer_instructions"]
                    self.assertIn(f"`{contract}`", text)
                    self.assertTrue((SKILLS / contract).is_file(), contract)

    def test_relative_skill_links_stay_in_the_collection(self) -> None:
        markdown = MarkdownIt()
        for path in SKILLS.rglob("*.md"):
            for block in markdown.parse(path.read_text(encoding="utf-8")):
                for token in block.children or []:
                    if token.type != "link_open":
                        continue
                    target = urlsplit(token.attrs["href"])
                    if target.scheme in {"http", "https", "mailto"} or not target.path:
                        continue
                    with self.subTest(path=path.relative_to(SKILLS), target=target.path):
                        linked = (path.parent / unquote(target.path)).resolve()
                        self.assertTrue(linked.is_relative_to(SKILLS))
                        self.assertTrue(linked.is_file())
