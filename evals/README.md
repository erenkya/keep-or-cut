# How skills are measured

Each task is a small project with planted problems. Claude Code gets the same prompt, model and tools in two conditions:

- **baseline**: no plugin
- **skill**: this repo's plugin is loaded

Nothing in the prompt mentions the skill. If Claude doesn't pick it up by itself, that counts against the skill, and the result shows it as "skill used: no".

## Running a task

Needs Python 3.9+ and a signed-in Claude Code. Runs count toward your own usage.

```
python3 evals/run.py api-auth-audit --condition baseline --runs 5
python3 evals/run.py api-auth-audit --condition skill --runs 5
```

Results are written to `evals/results/<task>/<condition>.json`.

## A task folder

| File | Purpose |
|---|---|
| `task.json` | The prompt and the shape of the answer |
| `fixture/` | The only files Claude can see |
| `expected.json` | The planted problems, and why each one is a problem |

`expected.json` stays outside `fixture/`, and each run gets a fresh copy of `fixture/` in a temporary folder.

## Scoring

Claude returns a list of endpoints. Each is compared with `expected.json` by method and path.

- **found**: planted problems that were reported
- **missed**: planted problems that were not reported
- **false alarms**: reported endpoints that are not planted problems

A run that ends in an error, or without a structured answer, is saved as failed. It is never scored as zero and never dropped silently.

## What is kept equal

- Only read tools (`Read`, `Grep`, `Glob`) and `Skill` are available, so Claude can't run the code.
- User settings and MCP servers aren't loaded. The skills and plugins that were active are saved with each run.
- The exact model name and Claude Code version are saved. Compare two results only if both match.

## Limits

- Five runs show large differences, not small ones. Read every run, not only the average.
- The fixtures are small and written for this repo. A good score here doesn't prove the same result on a large codebase.
- The same author wrote the fixtures and the skills. Committing the baseline first makes that visible but doesn't remove the bias.
- Matching by endpoint doesn't check whether the explanation is right. The reasons are saved so that they can be read.
