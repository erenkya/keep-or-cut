import subprocess
import tempfile
import unittest

from sync_roadmap import read_commits, sync

A, B = "a" * 40, "b" * 40
TEXT = """**Status:** 0 of 2 planned commits done.

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [ ] | 01 | `docs: one` | First | |
| [ ] | 02 | `docs: two` | Second | |
"""


class SyncTest(unittest.TestCase):
    def test_ticks_only_finished_items(self):
        out = sync(TEXT, {1: [A]})
        self.assertIn(f"| [x] | 01 | `docs: one` | First | [`aaaaaaa`](../../commit/{A}) |", out)
        self.assertIn("| [ ] | 02 | `docs: two` | Second | |", out)
        self.assertIn("**Status:** 1 of 2 planned commits done.", out)

    def test_running_twice_changes_nothing(self):
        once = sync(TEXT, {1: [A], 2: [B]})
        self.assertEqual(once, sync(once, {1: [A], 2: [B]}))

    def test_item_can_have_several_commits(self):
        out = sync(TEXT, {1: [A, B]})
        self.assertIn("`aaaaaaa`", out)
        self.assertIn("`bbbbbbb`", out)
        self.assertIn("1 of 2", out)

    def test_unticks_item_without_commit(self):
        self.assertEqual(TEXT, sync(sync(TEXT, {1: [A]}), {}))

    def test_rejects_unknown_item(self):
        with self.assertRaisesRegex(ValueError, "99"):
            sync(TEXT, {99: [A]})


class ReadCommitsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
             "-c", "commit.gpgsign=false", *args],
            cwd=self.root, check=True, capture_output=True,
        )

    def commit(self, *paragraphs):
        args = [part for p in paragraphs for part in ("-m", p)]
        self.git("commit", "--allow-empty", *args)

    def test_reads_trailers_and_skips_commits_without_one(self):
        self.commit("docs: one", "Why.", "Roadmap: 01")
        self.commit("fix: typo")
        self.commit("docs: two", "Roadmap: 12")
        self.assertEqual([1, 12], sorted(read_commits(self.root)))

    def test_rejects_trailer_that_is_not_a_number(self):
        self.commit("docs: one", "Roadmap: soon")
        with self.assertRaisesRegex(ValueError, "soon"):
            read_commits(self.root)


if __name__ == "__main__":
    unittest.main()
