"""Runs the whole tool against a stand-in for the claude command. No model is called."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import keep_or_cut as koc  # noqa: E402

# Does the task well only with the skill, unless FAKE says otherwise.
FAKE_CLAUDE = r'''#!{python}
import json, os, sys
args, prompt = sys.argv[1:], sys.stdin.read()
mode = os.environ.get("FAKE", "")
plugin = "--plugin-dir" in args
schema = args[args.index("--json-schema") + 1] if "--json-schema" in args else ""
used, text, structured = [], "", None
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({{"args": args, "prompt": prompt, "files": sorted(os.listdir("."))}}) + "\n")
if "passed" in schema:
    good = "GOOD" in prompt
    structured = {{"results": [{{"check": n, "passed": good, "reason": "r"}} for n in range(1, prompt.split("<checks>")[1].count(". ") + 1)]}}
    if mode == "lazy judge":
        structured["results"].pop()
elif schema:
    structured = {{"tests": [{{"name": "t", "prompt": "p", "files": [], "checks": ["a"]}}]}}
    if mode == "bad draft":
        structured["tests"][0]["files"] = [{{"path": "../../x", "content": "x"}}]
else:
    if plugin and mode != "never opened":
        used = ["keep-or-cut:demo"]
    good = {{"always good": True, "always bad": False, "hurts": not plugin}}.get(mode, plugin)
    text = "done"
    open("out.txt", "w").write("GOOD" if good else "BAD")
print(json.dumps({{"type": "system", "subtype": "init", "model": "m",
    "plugins": [{{"name": "keep-or-cut"}}] if plugin and mode != "not loaded" else []}}))
print(json.dumps({{"type": "assistant", "message": {{"content": [
    {{"type": "tool_use", "name": "Skill", "input": {{"skill": s}}}} for s in used]}}}}))
print(json.dumps({{"type": "result", "subtype": "success", "is_error": mode == "signed out",
    "result": "Not signed in" if mode == "signed out" else text,
    "structured_output": structured, "total_cost_usd": 0.01}}))
'''


class ToolTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skills, self.out, self.log = self.root / "skills", self.root / "out", self.root / "log"
        self.add_skill("demo", "description: Use for demos")
        claude = self.root / "bin" / "claude"
        claude.parent.mkdir()
        claude.write_text(FAKE_CLAUDE.format(python=sys.executable))
        claude.chmod(0o755)
        env = {"PATH": f"{claude.parent}{os.pathsep}{os.environ['PATH']}", "FAKE_LOG": str(self.log)}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)

    def add_skill(self, name, head):
        (self.skills / name).mkdir(parents=True)
        (self.skills / name / "SKILL.md").write_text(f"---\nname: {name}\n{head}\n---\nSECRET-RULE\n")

    def add_tests(self, name="demo", **changes):
        test = {"name": "t", "prompt": "do it", "files": [{"path": "in/a.txt", "content": "x"}],
                "checks": ["one", "two"], **changes}
        (self.out / "tests").mkdir(parents=True, exist_ok=True)
        (self.out / "tests" / f"{name}.json").write_text(json.dumps({"tests": [test]}))

    def tool(self, *args, fake=""):
        """Return (what was printed, error message or None)."""
        os.environ["FAKE"] = fake
        printed = io.StringIO()
        error = None
        with contextlib.redirect_stdout(printed):
            try:
                koc.main([*args, "--skills", str(self.skills), "--out", str(self.out)])
            except SystemExit as stop:
                error = str(stop.code)
        return printed.getvalue(), error

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def test_each_verdict(self):
        self.add_tests()
        for fake, verdict in {
            "": "KEEP", "hurts": "HURTS", "always good": "NOT NEEDED HERE",
            "always bad": "NO CLEAR HELP", "never opened": "NEVER OPENED",
            "signed out": "NOT TESTED", "not loaded": "NOT TESTED", "lazy judge": "NOT TESTED",
        }.items():
            with self.subTest(fake or "normal"):
                printed, error = self.tool("run", "--yes", fake=fake)
                self.assertIsNone(error)
                self.assertIn(f"**{verdict}**", printed)

    def test_both_sides_get_the_same_task_and_the_judge_is_blind(self):
        self.add_tests()
        self.tool("run", "--yes", "--tries", "1", "--parallel", "1")
        off, judge_off, on, judge_on = self.calls()
        self.assertEqual((off["prompt"], off["files"]), (on["prompt"], on["files"]))
        self.assertEqual(["in"], on["files"])
        without_plugin = on["args"][:on["args"].index("--plugin-dir")]
        self.assertEqual(off["args"], without_plugin)
        for judge in (judge_off, judge_on):
            self.assertNotIn("--plugin-dir", judge["args"])
            self.assertEqual([], judge["files"])
            self.assertNotIn("SECRET-RULE", judge["prompt"])
            before, work = judge["prompt"].split("</files_before_the_work>")
            self.assertIn("File in/a.txt:\nx", before)
            self.assertNotIn("in/a.txt", work)  # unchanged files aren't work

    def test_announced_number_of_calls_is_right(self):
        self.add_tests()
        with mock.patch("builtins.input", return_value="y") as question:
            self.tool("run", "--tries", "3")
        self.assertIn("makes 12 Claude calls", question.call_args[0][0])
        self.assertEqual(12, len(self.calls()))

    def test_nothing_runs_without_a_yes(self):
        self.add_tests()
        with mock.patch("builtins.input", return_value=""):
            self.assertIn("Nothing was run", self.tool("run")[1])
        self.assertEqual([], self.calls())

    def test_draft_writes_tests_once(self):
        self.assertIsNone(self.tool("draft", "--yes")[1])
        path = self.out / "tests" / "demo.json"
        self.assertEqual("p", json.loads(path.read_text())["tests"][0]["prompt"])
        path.write_text("mine")
        self.assertIn("left as they are", self.tool("draft", "--yes")[0])
        self.assertEqual("mine", path.read_text())

    def test_check_drafts_what_is_missing_and_runs_everything(self):
        self.add_skill("other", "description: x")
        self.add_tests("other")
        with mock.patch("builtins.input", return_value="y") as question:
            printed, error = self.tool("check", "--tests", "1", "--tries", "1", fake="always good")
        self.assertIsNone(error)
        question.assert_called_once()
        self.assertIn("2 skills makes about 9 Claude calls", question.call_args[0][0])
        self.assertEqual(9, len(self.calls()))
        self.assertIn("Claude wrote the tasks for demo and nobody", printed)

    def test_reviewed_tests_get_no_warning(self):
        self.tool("draft", "--yes")
        path = self.out / "tests" / "demo.json"
        self.assertIn("nobody has reviewed", self.tool("run", "--yes")[0])
        path.write_text(path.read_text().replace('"reviewed": false', '"reviewed": true'))
        self.assertNotIn("nobody has reviewed", self.tool("run", "--yes")[0])

    def test_unsafe_draft_is_not_saved(self):
        printed, error = self.tool("draft", "--yes", fake="bad draft")
        self.assertIn("outside its folder", printed)
        self.assertIsNotNone(error)
        self.assertFalse((self.out / "tests" / "demo.json").exists())

    def test_unusable_tests_stop_before_any_call(self):
        for changes, message in (
            ({"files": [{"path": "/etc/x", "content": ""}]}, "outside its folder"),
            ({"files": [{"path": "a/../../x", "content": ""}]}, "outside its folder"),
            ({"files": [{"path": "C:\\x", "content": ""}]}, "outside its folder"),
            ({"checks": []}, "no checks"), ({"prompt": " "}, "no prompt"),
        ):
            with self.subTest(message):
                self.add_tests(**changes)
                self.assertIn(message, self.tool("run", "--yes")[1])
        self.assertEqual([], self.calls())

    def test_skips_skills_it_cannot_test(self):
        self.add_skill("mine", "disable-model-invocation: true")
        self.add_skill("untested", "description: x")
        self.add_tests()
        printed, _ = self.tool("run", "--yes")
        self.assertIn("mine: skipped, only you", printed)
        self.assertIn("untested: skipped, no tests", printed)

    def test_says_when_scripts_were_not_run(self):
        (self.skills / "demo" / "go.sh").write_text("exit 1")
        self.add_tests()
        self.assertIn("were not run", self.tool("run", "--yes")[0])

    def test_points_out_tasks_that_cannot_show_a_benefit(self):
        def outcome(test, with_skill, passed, opened=False):
            return {"test": test, "with_skill": with_skill, "error": None, "skill_opened": opened,
                    "checks": [{"passed": p} for p in passed]}
        result = koc.decide([
            outcome("easy", False, [True] * 9), outcome("easy", True, [True] * 9),
            outcome("hard", False, [False]), outcome("hard", True, [True], opened=True)])
        self.assertEqual("NO CLEAR HELP", result["verdict"])
        text = koc.report([({"name": "demo", "has_scripts": False}, result)], ["m"])
        self.assertIn("without it in 1 of 2 tasks", text)
        self.assertIn("never opened it in: easy.", text)

    def test_list_is_free_and_reads_folded_descriptions(self):
        self.add_skill("folded", "description: >-\n  Use for\n  long text")
        self.add_skill("silent", "license: MIT")
        printed, _ = self.tool("list")
        self.assertIn("Use for long text", printed)
        self.assertIn("No description", printed)
        self.assertEqual([], self.calls())

    def test_plain_errors(self):
        self.assertIn("no skill called 'x'", self.tool("run", "x")[1])
        self.skills = self.root / "nowhere"
        self.assertIn("no skills folder", self.tool("list")[1])

    def test_examples_can_be_run(self):
        skills = koc.find_skills(ROOT / "examples" / "skills")
        for skill in skills:
            self.assertTrue(skill["description"])
            koc.load_tests(ROOT / "examples" / "demo" / "tests" / f"{skill['name']}.json")


if __name__ == "__main__":
    unittest.main()
