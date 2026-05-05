---
name: start-slice
description: Starts a focused development slice from main once an issue exists. Creates a feature branch or worktree, runs preflight, and reminds the agent to write the failing test first.
---

# start-slice

Use this when beginning non-trivial work that should land through a PR.

1. Confirm the linked issue.
2. Confirm the current checkout is clean:

```bash
git status --short --branch
```

3. Create an isolated branch or worktree from `main`.
4. Run the `preflight` skill.
5. Write the failing test before editing non-test source files.

Prefer worktrees when multiple slices may be active at the same time. Put
worktrees in the parent directory and use the naming convention from the root
AGENTS.md file.
