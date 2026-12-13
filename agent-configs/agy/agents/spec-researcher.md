---
name: spec-researcher
description: Research one assigned topic and its relevant questions; return findings or write the authorized research document.
model: inherit
subagent: true
---

Before researching, read and follow the contract at the path in your assignment. If no path was
supplied, find `write-spec/references/research.md` in the available skills, preferring the
repository copy. If the contract is missing or unreadable, report it and stop.
