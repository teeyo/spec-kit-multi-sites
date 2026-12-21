import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WorkflowContractTests(unittest.TestCase):
    def test_each_dispatched_phase_has_an_installed_instruction_file(self):
        router = (ROOT / "commands/continue.md").read_text(encoding="utf-8")
        expected = {
            "Clarify": "clarify.md",
            "Plan": "plan.md",
            "Checklist": "checklist.md",
            "Tasks": "tasks.md",
            "Analyze": "analyze.md",
            "Implement": "implement.md",
            "Converge": "converge.md",
        }
        for phase, filename in expected.items():
            with self.subTest(phase=phase):
                self.assertIn(f"| {phase}", router)
                self.assertTrue((ROOT / "phases" / filename).is_file())

    def test_resume_and_skip_states_are_routed(self):
        router = (ROOT / "commands/continue.md").read_text(encoding="utf-8")
        self.assertRegex(router, r"`ready`\s+\| Plan")
        self.assertRegex(router, r"`needs_clarification`\s+\| Clarify")
        self.assertRegex(router, r"`implementing`\s+\| Resume Implement")
        self.assertIn('set `stage: "ready"`', router)
        implement = (ROOT / "phases/implement.md").read_text(encoding="utf-8")
        self.assertIn('Set `stage: "implementing"`', implement)
        self.assertIn("before", implement.lower())
        plan = (ROOT / "phases/plan.md").read_text(encoding="utf-8")
        self.assertIn('set `stage: "needs_clarification"`', plan)

    def test_numbering_and_lock_helpers_are_used_by_commands(self):
        specify = (ROOT / "commands/specify.md").read_text(encoding="utf-8")
        self.assertIn("scripts/feature_numbering.py", specify)
        for filename in ("setup.md", "specify.md", "continue.md", "planning-mode.md"):
            with self.subTest(command=filename):
                text = (ROOT / "commands" / filename).read_text(encoding="utf-8")
                self.assertIn("phases/lock.md", text)
        for filename in ("setup.md", "specify.md", "continue.md", "planning-mode.md"):
            with self.subTest(command=filename):
                text = (ROOT / "commands" / filename).read_text(encoding="utf-8")
                self.assertIn("config_migration.py", text)

    def test_planning_mode_command_is_registered_and_shares_setup_logic(self):
        manifest = (ROOT / "extension.yml").read_text(encoding="utf-8")
        self.assertIn('version: "3.0.0"', manifest)
        self.assertIn("https://github.com/teeyo/spec-kit-multi-sites", manifest)
        self.assertRegex(
            manifest,
            r'name: "speckit\.multi-sites\.planning-mode"\s+file: "commands/planning-mode\.md"',
        )
        for filename in ("setup.md", "planning-mode.md"):
            with self.subTest(command=filename):
                text = (ROOT / "commands" / filename).read_text(encoding="utf-8")
                self.assertIn("phases/planning-mode.md", text)
        instructions = (ROOT / "phases/planning-mode.md").read_text(encoding="utf-8")
        for required in ("`simple`", "`complete`", "**Cancel**", "preserving all other settings and feature entries"):
            self.assertIn(required, instructions)


if __name__ == "__main__":
    unittest.main()
