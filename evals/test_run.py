import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

import run

EXPECTED = [{"method": "GET", "path": "/loans/{loan_id}"}, {"method": "POST", "path": "/sms"}]
TASK = {"prompt": "audit", "answer_schema": {"type": "object"}}


def events(answer, plugins=(), **result):
    return "\n".join(json.dumps(e) for e in [
        {"type": "system", "subtype": "init", "model": "m", "claude_code_version": "1",
         "skills": [], "plugins": [{"name": p, "path": "/Users/someone/x"} for p in plugins]},
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "field-kit:demo"}}]}},
        {"type": "result", "subtype": "success", "is_error": False, "num_turns": 2,
         "duration_ms": 1500, "structured_output": answer, **result},
    ])


class ScoreTest(unittest.TestCase):
    def test_ignores_parameter_names_case_and_trailing_slash(self):
        for path in ("/loans/{id}", "/loans/:id", "/loans/{loan_id}/", "/loans/{id}?full=1"):
            self.assertEqual("GET /loans/{}", run.endpoint_key("get", path))

    def test_splits_found_missed_and_false_alarms(self):
        result = run.score(
            [{"method": "GET", "path": "/loans/{id}"}, {"method": "GET", "path": "/tools"},
             {"method": "get", "path": "/loans/{x}"}], EXPECTED)
        self.assertEqual(["GET /loans/{}"], result["found"])
        self.assertEqual(["POST /sms"], result["missed"])
        self.assertEqual(["GET /tools"], result["false_alarms"])


class ParseTest(unittest.TestCase):
    def test_reads_answer_and_drops_local_paths(self):
        parsed = run.parse_events(events({"findings": []}, ["field-kit"]))
        self.assertIsNone(parsed["error"])
        self.assertEqual(["field-kit:demo"], parsed["skills_used"])
        self.assertNotIn("/Users", json.dumps(parsed))

    def test_missing_answer_is_an_error(self):
        self.assertEqual("no structured answer", run.parse_events(events(None))["error"])

    def test_claude_error_is_an_error(self):
        parsed = run.parse_events(events(None, is_error=True, result="not signed in"))
        self.assertEqual("not signed in", parsed["error"])

    def test_cut_off_stream_is_an_error(self):
        self.assertIn("stopped before", run.parse_events("not json\n")["error"])


class RunOnceTest(unittest.TestCase):
    """Uses a stand-in for the claude command, so no model is called."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "fixture").mkdir()
        (self.root / "fixture" / "app.py").write_text("x = 1\n")
        (self.root / "expected.json").write_text("{}")

    def run_with(self, condition, plugins):
        answer = {"findings": [{"method": "POST", "path": "/sms"}]}
        (self.root / "events").write_text(events(answer, plugins))
        fake = self.root / "claude"
        fake.write_text(f'#!/bin/sh\nls > "{self.root}/seen"\ncat "{self.root}/events"\n')
        os.chmod(fake, stat.S_IRWXU)
        return run.run_once(str(fake), self.root, TASK, EXPECTED, condition, "m", 1)

    def test_scores_a_run_and_shows_only_the_fixture(self):
        result = self.run_with("baseline", [])
        self.assertEqual(["POST /sms"], result["score"]["found"])
        self.assertEqual("app.py\n", (self.root / "seen").read_text())

    def test_wrong_setup_is_not_scored(self):
        for condition, plugins in (("baseline", ["field-kit"]), ("skill", [])):
            result = self.run_with(condition, plugins)
            self.assertIn("wrong setup", result["error"])
            self.assertIsNone(result["score"])

    def test_only_the_skill_condition_loads_the_plugin(self):
        self.assertNotIn("--plugin-dir", run.build_command("c", TASK, "baseline", "m", 1))
        self.assertIn("--plugin-dir", run.build_command("c", TASK, "skill", "m", 1))


if __name__ == "__main__":
    unittest.main()
