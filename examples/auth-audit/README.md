# Does Claude need a skill to find missing permission checks?

In this test, no.

`fixture/` is a small API with 29 endpoints. 8 of them have a planted permission gap, listed in `expected.json`. The other 21 follow the rules, though some look unprotected.

| | Result |
|---|---|
| Model | claude-sonnet-5-6, no skill |
| Runs | 5 |
| Gaps found | 8 of 8 in every run |
| False alarms | 0 |

`result-without-skill.json` holds the full answers. They were recorded with an earlier script that compared endpoints directly instead of asking a judge. It is in the git history: `git show 2e93b60:evals/run.py`.

`tests/test_auth_audit_example.py` starts the API, exploits every planted gap and checks that the other endpoints hold.

This is one small app. It says nothing about large codebases.
