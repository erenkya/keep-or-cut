# Roadmap

`claude-code-field-kit` is a Claude Code plugin with skills, hooks, a review agent and CLAUDE.md templates.
Each skill is tested on the same tasks with and without it, and the results are published either way.

**Status:** 11 of 43 planned commits done.

## Rules for this repo

1. **Test before skill.** Fixtures and the baseline result are committed before the skill exists.
2. **Publish bad results.** A skill that doesn't beat the baseline is fixed or removed, and `LESSONS.md` says why.
3. **One idea per commit.** The message says what changed, the body says why.
4. **No employer or client material.** All fixtures are written for this repo.
5. **AI use is stated.** The README says what Claude wrote and what was decided or corrected by hand.

## How commits map to this file

Every planned commit has a number. The real commit carries it as a trailer:

```
feat(skills): add api-auth-audit

Flags API routes that have no server-side permission check.

Roadmap: 12
```

A commit can't contain its own hash, so the hash is filled in here by a later commit.
From commit 07 on, a script does this by reading the trailers from `git log`.
Those sync commits only touch this file, so they aren't listed.
Unplanned work, such as a bug fix, goes under [Unplanned commits](#unplanned-commits).

## Overview

| Milestone | Commits | Done when | Release |
|---|---|---|---|
| M0 Foundation | 01-07 | The empty plugin installs and passes validation in CI | |
| M1 First measured skill | 08-15 | `api-auth-audit` has a with/without results table | v0.1.0 |
| M2 Hooks and review agent | 16-21 | Each hook has a passing test for "blocks" and "allows" | |
| M3 CLAUDE.md templates | 22-27 | Every rule in every template has a stated reason | v0.2.0 |
| M4 Four more skills | 28-39 | Each skill has a baseline and a result | |
| M5 Release | 40-43 | Install works on a clean machine from the README alone | v1.0.0 |

## Planned layout

```
.claude-plugin/marketplace.json
plugins/field-kit/
  .claude-plugin/plugin.json
  skills/<skill-name>/SKILL.md
  agents/reviewer.md
  hooks/hooks.json
claude-md/            templates to copy into a project
evals/                fixtures, runner, results
scripts/
CLAUDE.md             rules for working on this repo
LESSONS.md
```

## M0 Foundation

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [x] | 01 | `docs: add roadmap` | This file | [`232b9e9`](../../commit/232b9e9b73b34a074e307fa7a0af49e9a58baf81) |
| [x] | 02 | `chore: add license and gitignore` | MIT license, ignored files | [`827ff53`](../../commit/827ff53e93906a4e3abb1991eae7b8c85dba2d08) |
| [x] | 03 | `docs: add readme` | Goal, status, how AI was used | [`9852f87`](../../commit/9852f8785366eab3e38406a381ee8c1d1172bc08) |
| [x] | 04 | `docs: add CLAUDE.md for this repo` | The rules above, as instructions for the agent | [`2671848`](../../commit/267184816192df8195fb310108127bb4582cb3cc) |
| [x] | 05 | `feat(plugin): add manifest and marketplace` | `plugin.json`, `marketplace.json` | [`ac5e7d8`](../../commit/ac5e7d80d25ebca3768f7255c253a2b01d287c9f) |
| [x] | 06 | `ci: validate plugin on every push` | `claude plugin validate` in GitHub Actions | [`de61a4b`](../../commit/de61a4b46781f5950f78676517f1399bd1fc778a) |
| [x] | 07 | `feat(scripts): sync roadmap from commit trailers` | Ticks boxes and fills in hashes | [`106bfb1`](../../commit/106bfb15c0fab9306f3d26123dff78039d86f2cd) |

## M1 First measured skill: `api-auth-audit`

Finds API routes that have no server-side permission check.

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [x] | 08 | `docs(evals): describe the method` | Tasks, scoring, number of runs, known limits | [`b0e1132`](../../commit/b0e1132a6ce220b31fe2b159358dd5f1d213b6d0) |
| [x] | 09 | `feat(evals): add runner` | Runs one task with and without a skill, saves raw output | [`2e93b60`](../../commit/2e93b60b51a50a963d726b8821bd078c28c9f73b) |
| [x] | 10 | `test(evals): add auth fixtures` | Small API with planted gaps, plus safe routes that look risky | [`ef7ede7`](../../commit/ef7ede786176350864aeb20dd9bf3ecae616cc1c) |
| [x] | 11 | `test(evals): record auth baseline` | Result without the skill | [`b0d258d`](../../commit/b0d258d2c23efdcc9f9dae80a5759fccf1789563) |
| [ ] | 12 | `feat(skills): add api-auth-audit` | First version of the skill | |
| [ ] | 13 | `test(evals): record api-auth-audit result` | Missed gaps, false alarms, token use | |
| [ ] | 14 | `fix(skills): address api-auth-audit failures` | Changes based on 13, with a new run | |
| [ ] | 15 | `docs: publish first results table` | README table, tag `v0.1.0` | |

## M2 Hooks and review agent

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [ ] | 16 | `feat(hooks): block secrets before write` | Stops keys and tokens from being written to files | |
| [ ] | 17 | `test(hooks): cover secret blocking` | Real-looking fake keys, and harmless strings that must pass | |
| [ ] | 18 | `feat(hooks): require passing tests before finish` | The agent can't end its work on a failing test run | |
| [ ] | 19 | `test(hooks): cover the test gate` | Pass, fail and no-tests cases | |
| [ ] | 20 | `feat(agents): add reviewer` | Reviews changes in a separate context, without editing files | |
| [ ] | 21 | `test(evals): measure reviewer on planted bugs` | Bugs found, false alarms | |

## M3 CLAUDE.md templates

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [ ] | 22 | `docs(claude-md): add working principles` | Shared rules, each with the mistake it prevents | |
| [ ] | 23 | `docs(claude-md): add next.js template` | Structure, server-side checks, test commands | |
| [ ] | 24 | `docs(claude-md): add fastapi template` | Typing, validation, async rules | |
| [ ] | 25 | `docs(claude-md): add spring boot template` | Layers, transactions, test slices | |
| [ ] | 26 | `test(evals): compare work with and without a template` | One template, same task, both results | |
| [ ] | 27 | `docs: add lessons` | What failed so far and why, tag `v0.2.0` | |

## M4 Four more skills

Same order each time: baseline, skill, result.

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [ ] | 28 | `test(evals): add rag-eval fixtures and baseline` | Small document set with known answers | |
| [ ] | 29 | `feat(skills): add rag-eval` | Builds a test set and metrics for a RAG system | |
| [ ] | 30 | `test(evals): record rag-eval result` | Comparison with 28 | |
| [ ] | 31 | `test(evals): add mcp-server-review fixtures and baseline` | MCP server with vague tools and missing limits | |
| [ ] | 32 | `feat(skills): add mcp-server-review` | Reviews tool descriptions, permissions and errors | |
| [ ] | 33 | `test(evals): record mcp-server-review result` | Comparison with 31 | |
| [ ] | 34 | `test(evals): add prompt-regression fixtures and baseline` | Prompt pairs where one version is worse | |
| [ ] | 35 | `feat(skills): add prompt-regression` | Shows what a prompt change broke | |
| [ ] | 36 | `test(evals): record prompt-regression result` | Comparison with 34 | |
| [ ] | 37 | `test(evals): add kvkk-check fixtures and baseline` | App that sends made-up personal data to several places | |
| [ ] | 38 | `feat(skills): add kvkk-check` | Maps where personal data goes. Not legal advice | |
| [ ] | 39 | `test(evals): record kvkk-check result` | Comparison with 37 | |

## M5 Release

| Done | # | Commit | What it contains | Hash |
|---|---|---|---|---|
| [ ] | 40 | `docs: publish full results` | All skills in one table, including weak ones | |
| [ ] | 41 | `docs: verify install on a clean machine` | Fixes to the steps that didn't work | |
| [ ] | 42 | `docs: add demo recording` | Short recording of one skill finding a planted gap | |
| [ ] | 43 | `chore: release v1.0.0` | Changelog, final version, tag `v1.0.0` | |

## Unplanned commits

| Commit | Why it was needed | Hash |
|---|---|---|

## Not planned

- A large skill collection. Five tested skills are easier to trust than fifty untested ones.
- Skills copied from other repos. Useful ones are linked instead.
