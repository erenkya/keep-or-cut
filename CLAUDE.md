# keep-or-cut

One Python file, `keep_or_cut.py`, that compares Claude Code with and without a skill.

- Run the tests: `python3 -m unittest discover -s tests`. They use a stand-in for the `claude` command and never call a model. The auth example needs `pip install fastapi httpx httpx2` and is skipped without it.
- Standard library only, Python 3.9+. People should be able to download one file and run it.
- Both sides of a comparison must differ only in the skill. A change to `call_claude` or `try_once` needs a test that proves this.
- A failed try is never scored. Show `NOT TESTED` instead.
- Tests and skills can come from strangers. Never give Claude tools that run commands, and never write outside the temporary folder.
- Never tell people to delete a skill. The tool gives hints.
- The README names four agents (Writer, Worker A, Worker B, Judge). Keep it, `docs/agents.svg` and the code in step.
- Everything the user reads is in short, plain sentences, without words like "ablation" or "baseline".
- Don't change a published result or an example's checks to get a nicer outcome.
