---
name: release-notes
description: Use when writing release notes, a changelog entry or a "what's new" text from commits or a list of changes.
---

# Release notes

Our readers are shop owners, not developers.

1. Start with `## <version> (<date as YYYY-MM-DD>)`. Use the date the user gives. If there is none, write `(date?)`.
2. If something breaks for the reader, put it first under `### Do this before you update`, as steps.
3. Then `### New` and `### Fixed`. Leave out a section that would be empty.
4. Leave out internal work such as refactoring, tests, CI and dependency updates.
5. One line per change, at most 15 words, starting with what the reader can now do or no longer has to put up with.
6. End with `Questions? Write to the support desk.`
