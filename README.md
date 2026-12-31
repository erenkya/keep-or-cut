# claude-code-field-kit

Skills, hooks, a review agent and CLAUDE.md templates for Claude Code, packaged as one plugin.

Many skill collections ask you to trust that a skill helps. Here, each skill is run on the same tasks with and without it, and the result is published even when the skill loses.

**Status: early.** The foundation is in place and there are no skills yet. [ROADMAP.md](ROADMAP.md) lists every planned commit and links the finished ones.

## What is planned

| Part | Purpose |
|---|---|
| `api-auth-audit` | Finds API routes with no server-side permission check |
| `rag-eval` | Builds a test set and metrics for a RAG system |
| `mcp-server-review` | Reviews an MCP server's tool descriptions, permissions and errors |
| `prompt-regression` | Shows what a prompt change broke |
| `kvkk-check` | Maps where personal data goes in a codebase (KVKK is Türkiye's data protection law). Not legal advice |
| Hooks | Block secrets from being written, require passing tests before the agent finishes |
| Review agent | Reviews changes in a separate context, without editing files |
| CLAUDE.md templates | Next.js, FastAPI and Spring Boot, with a reason for each rule |

## Install

In Claude Code 2.1.275 or later:

```
/plugin install field-kit --marketplace erenkya/claude-code-field-kit
```

It installs today, but it is an empty plugin until the first skill lands in v0.1.0.

## How it is tested

1. Write a small project with planted problems, plus safe code that looks risky.
2. Run Claude Code on it without the skill and commit the result.
3. Write the skill, run the same task again and commit that result.

Because the baseline is committed first, the git history shows the order.

## How AI was used

This repo is about working with a coding agent, and it is built with one. Claude proposed the structure and wrote the first version of the files, including this README. Eren Kaya chose the idea and the goal, and is responsible for what is published here.

## License

[MIT](LICENSE)
