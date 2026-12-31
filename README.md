# keep-or-cut

**Find out which of your Claude Code skills actually help.**

A skill is a text file that teaches Claude how to do something your way. It's easy to collect dozens of them, and hard to tell which ones make a difference.

keep-or-cut gives Claude the same task twice, once with the skill and once without it. Then it tells you what changed, in plain words.

| Result | What it means |
|---|---|
| **KEEP** | Claude did clearly better with the skill |
| **NOT NEEDED HERE** | Claude already did the tasks well without it |
| **NO CLEAR HELP** | It made no clear difference |
| **HURTS** | Claude did clearly worse with it |
| **NEVER OPENED** | Claude never used it, so its description may be unclear |
| **NOT TESTED** | Something went wrong, so there is no result |

It never deletes or changes a skill. That stays your decision.

## A real result

These are the two example skills in this repo, tried with claude-sonnet-5-5:

| Skill | Without it | With it | Result |
|---|---|---|---|
| `fix-typos`: corrects spelling | 100% | 100% | **NOT NEEDED HERE** |
| `release-notes`: a team's own rules for release notes | 36% | 82% | **KEEP** |

Claude can already spell. It can't guess your team's rules, so that is where a skill helps.

The skill missed 100% because Claude added a short note after the release text, and two checks counted that note as part of it. The checks were left as they were. Every answer is in [examples/demo/results](examples/demo/results).

## Try it

You need Python 3.9 or later and [Claude Code](https://code.claude.com/docs), signed in. There is nothing else to install.

```
git clone https://github.com/erenkya/keep-or-cut
cd keep-or-cut
```

Start with the two example skills:

```
python3 keep_or_cut.py run --skills examples/skills --out examples/demo
```

Then use your own:

```
python3 keep_or_cut.py list              # shows your skills, free
python3 keep_or_cut.py check my-skill    # tests one skill
python3 keep_or_cut.py check             # tests all of them
```

**You don't have to write tests.** Claude reads each skill and writes the tasks for it. They are saved in `keep-or-cut/tests/`, so the next check uses the same ones.

Do have a look at them, because a bad test gives a wrong answer. Until you do, the report says that nobody has reviewed them. To read them before anything runs, use `draft` first and then `run`.

## What it costs

It uses your own Claude usage. With the default settings, one skill takes 1 call to draft and 16 calls to run. It tells you the number and asks before it starts.

## How it works

1. Each try starts in a new, empty folder with only the files the task needs.
2. Your other skills, settings and MCP servers are left out, so only one thing changes.
3. A second Claude call compares the work with the starting files and a list of checks. It isn't told whether the skill was there.
4. A gap of 15 percentage points or more counts as a clear difference.

## What it can't tell you

- **It's a hint, not proof.** A few tries on two tasks can miss things. Use `--tries 5` for a skill you care about.
- **It doesn't run commands.** A skill that comes with scripts may do better in real use, and the report says so.
- **Claude writes the draft tasks after reading the skill,** which can favor the skill. That's why you should review them.
- **Skills that only you can start** (`disable-model-invocation`) are skipped.

## Other tools

Claude Code has its own `claude plugin eval`, which also compares results with and without a plugin. It has more ways to grade and suits people who publish plugins. keep-or-cut is for a quick look at the skills folder you already have.

## Its first bug

The first real run gave `fix-typos` only 75%, with and without the skill. The checker couldn't see the original file, so it failed checks like "no sentence was added". Now it sees the starting files, and the same tasks score 100%.

## Why I built it

I was about to write a skill that finds missing permission checks in an API. Before writing it, I hid 8 security gaps in a small app and asked Claude to find them without any skill. It found all 8, five times out of five, with no false alarms. That skill had nothing to add there. The app, the answers and the raw results are in [examples/auth-audit](examples/auth-audit).

## How AI was used

Claude wrote the first version of the code, the tests and this README. Eren Kaya came up with the idea, set the direction and is responsible for what is published here.

## License

[MIT](LICENSE)
