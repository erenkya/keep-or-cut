# keep-or-cut

**Find out which of your Claude Code skills actually help.**

A skill is a text file that teaches Claude how to do something your way. It's easy to collect dozens of them, and hard to tell which ones make a difference.

keep-or-cut gives Claude the same task twice, once without the skill and once with it. Then it tells you in plain words what changed.

![Your skill goes to the Writer, which writes tasks. Worker A does them without the skill, Worker B with it. The Judge checks both, and you get a result.](docs/agents.svg)

[Get started](#get-started) · [Meet the agents](#meet-the-agents) · [Read your result](#read-your-result) · [Questions](#questions) · [Technical details](#technical-details)

---

## Get started

You need Python 3.9 or later and [Claude Code](https://code.claude.com/docs), signed in. There is nothing else to install.

**1. Download it**

```
git clone https://github.com/erenkya/keep-or-cut
cd keep-or-cut
```

**2. Try it with the two example skills**

```
python3 keep_or_cut.py run --skills examples/skills --out examples/demo
```

It tells you how many Claude calls it will make and waits for your yes. At the end you get a table like this one:

| Skill | Without it | With it | Opened | Result |
|---|---|---|---|---|
| fix-typos | 100% | 100% | 4 of 4 | **NOT NEEDED HERE** |
| release-notes | 36% | 82% | 4 of 4 | **KEEP** |

This is a real result, from the two example skills in this repo. Claude can already spell, so a skill for that adds nothing. It can't guess a team's own rules for release notes, so that skill helps. All answers are in [examples/demo/results](examples/demo/results).

**3. Check your own skills**

```
python3 keep_or_cut.py list              # shows your skills, free
python3 keep_or_cut.py check my-skill    # writes the tasks, then runs them
```

> [!NOTE]
> `check` is new. Running tasks and judging them has been used with real skills, but letting the Writer create the tasks has so far only been tested with a stand-in for Claude. If something looks wrong, please [open an issue](https://github.com/erenkya/keep-or-cut/issues).

keep-or-cut never deletes or changes a skill. That stays your decision.

## Meet the agents

Four agents share the work. Each one is a separate Claude Code session with one job, and none of them sees another's conversation.

| Agent | Its job | What it gets | What it doesn't get |
|---|---|---|---|
| ✏️ **Writer** | Writes the test tasks and a checklist for each | The skill's main file | Any tools |
| 🔨 **Worker A** | Does the task without the skill | The task and its files | The skill |
| 📖 **Worker B** | Does the same task with the skill | The task, its files and the skill | Your other skills |
| ⚖️ **Judge** | Goes through the checklist, one piece of work at a time | The task, the starting files, the finished work and the checklist | Whether the skill was there |

**Why four?** If one Claude did everything, it would know which answer had the skill and could favor it. Splitting the work keeps the comparison fair.

The last step isn't an agent. Simple code counts the checks that were met and picks the result, so the same numbers always give the same answer.

## Read your result

| Result | What it means | What you could do |
|---|---|---|
| **KEEP** | Claude did clearly better with the skill | Keep it |
| **NOT NEEDED HERE** | Claude already did the tasks well without it | Try harder tasks, or see if you miss it |
| **NO CLEAR HELP** | It made no clear difference | Read the answers. The skill may be too vague |
| **HURTS** | Claude did clearly worse with it | Read the failed checks to see why |
| **NEVER OPENED** | Claude never used it | Make its description say when to use it |
| **NOT TESTED** | Something went wrong | See the reason in the report, then run it again |

It's a hint, not proof. It covers only the tasks that were tried.

## Questions

**Do I have to write tests?**
No. The Writer does it for you. The tasks are saved in `keep-or-cut/tests/`, and the next check uses the same ones. Do have a look at them, because a bad test gives a wrong answer. Until you do, the report says that nobody has reviewed them.

**I want to read the tasks before anything runs.**
Use two steps:

```
python3 keep_or_cut.py draft my-skill
python3 keep_or_cut.py run my-skill
```

When you're happy with the tasks, change `"reviewed": false` to `true` in the file.

**Can I check all my skills at once?**
Yes, run `check` without a name. With many skills that is a lot of Claude calls, so look at the number before you say yes.

**What does it cost?**
It uses your own Claude usage. With the default settings a new skill takes about 17 calls. After each run you see how much usage Claude Code counted.

**Is it safe to test a skill from the internet?**
The agents can't run commands or open web pages, and they work in temporary folders. That lowers the risk, but read a stranger's skill before you use it anywhere.

**My skills are somewhere else.**
Point to the folder: `python3 keep_or_cut.py check --skills path/to/skills`

---

# Technical details

## What happens in a check

```mermaid
sequenceDiagram
    actor You
    participant K as keep-or-cut
    participant W as Writer
    participant A as Worker A (no skill)
    participant B as Worker B (skill)
    participant J as Judge
    You->>K: check my-skill
    K->>You: number of calls, continue?
    You->>K: yes
    K->>W: the skill's main file
    W-->>K: tasks, files and checks
    loop every task, every try
        K->>A: task and files
        A-->>K: answer and changed files
        K->>J: work and checks
        J-->>K: a reason and a pass or fail for each check
        K->>B: same task and files, plus the skill
        B-->>K: answer and changed files
        K->>J: work and checks
        J-->>K: a reason and a pass or fail for each check
    end
    K->>You: report
```

The Writer only runs when a skill has no tasks yet. Three tries run at the same time by default, so the real order varies.

## What keeps the comparison fair

- Every try starts in a new temporary folder that holds only the task's files.
- Both Workers get the same prompt, model, tools and limits. The one difference is that Worker B's session loads the skill, wrapped in a small plugin.
- Your own settings, other skills, plugins and MCP servers are left out. Skills built into Claude Code stay available to both Workers.
- Nothing tells Worker B to use the skill. If it doesn't open it, that is part of the result.
- The Judge writes its reason before its decision.
- A failed try is never counted as a bad score. The skill is shown as NOT TESTED.

## How the result is chosen

The score is the share of checks that were met, over all tasks and tries. The rules are applied in this order:

1. Any try failed: **NOT TESTED**
2. Worker B never opened the skill: **NEVER OPENED**
3. At least 15 percentage points better with the skill: **KEEP**
4. At least 15 percentage points worse with the skill: **HURTS**
5. At least 95% without the skill: **NOT NEEDED HERE**
6. Anything else: **NO CLEAR HELP**

The 15 points are a rule of thumb, not a statistical test. Use more tries for a skill you care about.

## What each agent may do

| Agent | Default model | Tools |
|---|---|---|
| Writer | `sonnet` | None |
| Workers | `sonnet` | `Read`, `Write`, `Edit`, `Grep`, `Glob`, `Skill` |
| Judge | `sonnet` | None |

All of them run as `claude -p` in restricted mode, which keeps file access inside the temporary folder. Commands embedded in a skill are turned off. Each call stops after 15 minutes or at the usage limit.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--skills` | `~/.claude/skills` | Your skills folder |
| `--out` | `./keep-or-cut` | Where tasks and results are saved |
| `--tests` | 2 | Tasks to write per skill |
| `--tries` | 2 | Tries per task, for each Worker |
| `--parallel` | 3 | Tries at the same time |
| `--model` | `sonnet` | Model for the Writer and the Workers |
| `--judge-model` | `sonnet` | Model for the Judge |
| `--max-usd` | 1.0 | Usage limit for each Claude call |
| `--yes` | off | Don't ask before using Claude |

Calls per skill: `tasks × tries × 4`, plus 1 if the Writer has to write the tasks.

## Files

```
keep-or-cut/
  tests/my-skill.json      the tasks, yours to edit
  results/my-skill.json    every answer, every check and the Judge's reasons
  report.md                the table and one sentence per skill
```

A task looks like this:

```json
{
  "reviewed": true,
  "tests": [
    {
      "name": "typos in a file",
      "prompt": "Fix the typos in welcome.txt.",
      "files": [{ "path": "welcome.txt", "content": "Welcom to our libary!" }],
      "checks": ["Welcome and library are spelled correctly in welcome.txt"]
    }
  ]
}
```

Good checks can be answered with yes or no by looking at the work, and describe something you would care about.

## Limits

- **A few tries can miss things.** Small differences need more tasks and more tries.
- **No commands are run.** A skill that comes with scripts may do better in real use, and the report says so.
- **The Writer reads the skill,** so its tasks can favor it. That's why you should review them.
- **The Judge can be wrong.** Its reasons are saved so that you can check them.
- **Each task is one message.** Skills that need a conversation can't be judged fairly.
- **Skills that only you can start** (`disable-model-invocation`) are skipped.

## Other tools

Claude Code has its own `claude plugin eval`, which also compares results with and without a plugin. It has more ways to grade and suits people who publish plugins. keep-or-cut is for a quick look at the skills folder you already have.

## The story behind it

**It started with a skill I didn't need.** I was about to write one that finds missing permission checks in an API. First I hid 8 security gaps in a small app and asked Claude to find them without any skill. It found all 8, five times out of five, with no false alarms. The app and the raw results are in [examples/auth-audit](examples/auth-audit).

**The first bug it found was its own.** In the first real run, `fix-typos` got only 75%, with and without the skill. The Judge couldn't see the original file, so it failed checks like "no sentence was added". Now it gets the starting files, and the same tasks score 100%.

**Next: skills that many people use.** The first try with one of them is in [experiments/popular-skills](experiments/popular-skills). Most of the tasks turned out too easy to tell, so the report now points that out.

## Working on the code

Everything is in [keep_or_cut.py](keep_or_cut.py), with no dependencies. The tests use a stand-in for the `claude` command, so they are free to run:

```
python3 -m unittest discover -s tests
```

[CLAUDE.md](CLAUDE.md) has the rules a coding agent should follow here.

## How AI was used

Claude wrote the first version of the code, the tests, the drawing and this README. Eren Kaya came up with the idea, set the direction and is responsible for what is published here.

## License

[MIT](LICENSE)
