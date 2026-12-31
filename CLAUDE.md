# Working on this repo

A Claude Code plugin whose skills are measured before they are published. Read `ROADMAP.md` before starting: it says which commit comes next.

## Commands

- Validate the marketplace: `claude plugin validate --strict .`
- Validate the plugin: `claude plugin validate --strict ./plugins/field-kit`
- Run the script tests: `python3 -m unittest discover -s scripts`
- Run the eval runner's tests: `python3 -m unittest discover -s evals`
- Update the roadmap after committing: `python3 scripts/sync_roadmap.py`

## Commits

- One roadmap item per commit. End the message with a `Roadmap: <number>` trailer.
- The subject says what changed. The body says why.
- Work that isn't on the roadmap gets no trailer and goes in the "Unplanned commits" table.
- Don't rewrite pushed history. The roadmap links to commit hashes.

## Skills and evals

- Commit fixtures and the baseline before writing the skill. A baseline recorded afterwards proves nothing.
- Don't edit a fixture to make a skill pass. If a fixture is wrong, fix it in its own commit and rerun the baseline as well.
- Report the numbers the runner produced, including the bad ones. Never estimate or round up a result.
- A skill must not mention its fixtures or their planted problems.
- Keep `SKILL.md` short. Move long reference material to a separate file next to it.

## Content

- Never add code, documents or data from an employer or client. Write fixtures from scratch.
- Fake keys and personal data in fixtures must be obviously made up.
- The README describes only what works today. Everything else is marked as planned.
