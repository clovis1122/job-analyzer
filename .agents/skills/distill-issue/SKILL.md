---
name: distill-issue
description: Drafts a GitHub issue from a brief request using the project's development-slice template. Use whenever a non-trivial slice is about to be worked on but no issue exists yet.
---

# distill-issue

Turn a short user request into a focused GitHub issue before implementation.

Use the development-slice template fields:

- Problem
- Intended Outcome
- Non-Goals
- Acceptance Criteria
- Test Expectations
- Architecture Impact
- Blockers Or Dependencies

Create the issue with `gh issue create` against:

```text
clovis1122/job-analyzer
```

Return the created issue URL as the linked-issue artifact for AGENTS.md.
