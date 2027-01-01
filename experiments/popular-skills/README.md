# Do popular skills make a difference?

**One of three is done, and the answer is: these tasks were mostly too easy to tell.**

| Task for `web-design-guidelines` | Without it | With it | Opened |
|---|---|---|---|
| Review a settings form with 6 problems | 24 of 24 | 24 of 24 | 3 of 4 |
| Review a photo gallery with 6 problems | 24 of 24 | 24 of 24 | 4 of 4 |
| Review a component that is already good | 11 of 20 | 14 of 20 | 4 of 4 |
| Fix a filter menu | 24 of 24 | 24 of 24 | 0 of 4 |

The numbers are checks met over 4 tries, with claude-sonnet-5-5.

- Claude found every planted problem without the skill, so the skill had nothing left to add there.
- With the good component there were fewer false alarms with the skill, but the gap is too small for so few tries.
- Claude never opened the skill for the filter menu. The skill is meant for reviews and that task asks for a fix, so the task was a poor match. That is a mistake in the task, not in the skill.

**This doesn't show that the skill is unhelpful.** It shows that these tasks can't answer the question. The tasks were published before this run and have not been changed since.

## The skills

| Skill | From | What it does |
|---|---|---|
| `react-best-practices` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Rules for faster React and Next.js code |
| `web-design-guidelines` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Reviews UI code |
| `codebase-design` | [mattpocock/skills](https://github.com/mattpocock/skills) | Helps design modules |

## Run it

```
sh experiments/popular-skills/get-skills.sh
python3 keep_or_cut.py run --tries 4 --skills experiments/popular-skills/skills --out experiments/popular-skills
```

That is 4 tasks per skill, each tried 4 times with and 4 times without the skill: 192 Claude calls in total. Add a skill's name after `run` to test only that one.

## How the skills were chosen

They are widely used, and they can be judged fairly with files alone. Skills that need a browser, the internet, a test run or a conversation with the user were left out, because this tool would make them look worse than they are.

## How the tasks were written

- Claude wrote them after reading the skills. The checks describe things a user would care about, not the wording of a skill.
- No task mentions a skill or its rules.
- One review task uses a component that is already good, to see whether a skill causes false alarms.

## Read the results with care

They say how these versions did on these 12 tasks with one model. "No clear help" doesn't mean a skill is bad. It may help with larger projects, other models or work that isn't covered here.
