import tempfile
import unittest
from pathlib import Path

import check_agents

AGENT = """---
name: {name}
description: Does a thing.
tools:
{tools}
{extra}---

# {name}

Body.
"""


class LintTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.agents = self.root / "running-campaign" / "agents"
        self.agents.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write_agent(self, file, name="Helper", tools="  - read", extra=""):
        (self.agents / file).write_text(
            AGENT.format(name=name, tools=tools, extra=extra), encoding="utf-8")

    def test_valid_agent_with_handoff_passes(self):
        self.write_agent("a.md", "Alpha", extra=(
            "handoffs:\n  - label: Next\n    agent: Beta\n"
            "    prompt: Continue.\n    send: false\n"))
        self.write_agent("b.md", "Beta", tools="  - github/issue_read\n  - github/*")
        self.assertEqual(check_agents.run(self.root), [])

    def test_bare_server_name_is_rejected(self):
        self.write_agent("a.md", tools="  - github")
        problems = check_agents.run(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("unknown tool 'github'", problems[0])

    def test_empty_tools_requires_comment(self):
        (self.agents / "a.md").write_text(
            "---\nname: A\ndescription: D\ntools: []\n---\n\n# A\n", encoding="utf-8")
        self.assertIn("disables every tool", check_agents.run(self.root)[0])
        (self.agents / "a.md").write_text(
            "---\nname: A\ndescription: D\ntools: []  # Supplied text only\n---\n\n# A\n",
            encoding="utf-8")
        self.assertEqual(check_agents.run(self.root), [])

    def test_missing_name_and_bad_handoff_send(self):
        (self.agents / "a.md").write_text(
            "---\ndescription: D\ntools:\n  - read\nhandoffs:\n  - label: Go\n"
            "    agent: agent\n    send: maybe\n---\n\n# A\n", encoding="utf-8")
        problems = "\n".join(check_agents.run(self.root))
        self.assertIn("'name' is required", problems)
        self.assertIn("'send' must be true or false", problems)

    def test_handoff_target_must_exist(self):
        self.write_agent("a.md", extra="handoffs:\n  - label: Go\n    agent: Nobody\n")
        problems = check_agents.run(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("agent 'Nobody' does not match", problems[0])

    def test_duplicate_names_and_long_body(self):
        self.write_agent("a.md", "Same")
        self.write_agent("b.md", "Same")
        (self.agents / "c.md").write_text(
            "---\nname: C\ndescription: D\ntools:\n  - read\n---\n\n# C\n"
            + "x" * 30_001, encoding="utf-8")
        problems = "\n".join(check_agents.run(self.root))
        self.assertIn("name 'Same' is also used", problems)
        self.assertIn("the limit is 30000", problems)

    def test_missing_front_matter(self):
        (self.agents / "a.md").write_text("# Title\n", encoding="utf-8")
        self.assertIn("missing YAML front matter", check_agents.run(self.root)[0])

    def test_agent_directory_readme_is_not_linted_as_an_agent(self):
        self.write_agent("a.md")
        (self.agents / "README.md").write_text("# Agent guide\n", encoding="utf-8")
        self.assertEqual(check_agents.run(self.root), [])

    def test_prompt_files(self):
        prompts = self.root / "running-campaign" / "prompts"
        prompts.mkdir()
        (prompts / "good.prompt.md").write_text(
            "---\ndescription: Loot\nagent: agent\n---\n\nRoll for ${input:tier:Tier}.\n",
            encoding="utf-8")
        (prompts / "bad.prompt.md").write_text(
            "---\nagent: Ghost\n---\n\nUse ${env:HOME}.\n", encoding="utf-8")
        problems = "\n".join(check_agents.run(self.root))
        self.assertNotIn("good.prompt.md", problems)
        self.assertIn("bad.prompt.md: 'description' is required", problems)
        self.assertIn("unrecognized prompt variable '${env:HOME}'", problems)
        self.assertIn("bad.prompt.md: agent 'Ghost' does not match", problems)

    def test_skill_name_must_match_directory(self):
        skill = self.root / "running-campaign" / "skills" / "my-skill"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: other-skill\ndescription: Does it.\n---\n\nSteps.\n",
            encoding="utf-8")
        problems = check_agents.run(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("must match the directory name", problems[0])

    def test_repository_passes(self):
        root = Path(__file__).resolve().parents[2]
        self.assertEqual(check_agents.run(root), [])


if __name__ == "__main__":
    unittest.main()
