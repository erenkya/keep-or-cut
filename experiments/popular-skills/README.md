# Do popular skills make a difference?

**No results yet.** The tasks are published first, so they can't be adjusted to fit a result.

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
