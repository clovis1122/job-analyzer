---
name: preflight
description: Audits a fresh checkout before code work begins. Verifies git remote configuration, branch context, GitHub CLI auth when needed, and Python/uv availability. Use whenever AGENTS.md asks for the preflight artifact.
---

# preflight

Run these checks from the repository root and paste the output into chat when
AGENTS.md asks for a preflight artifact:

```bash
git status --short --branch
git remote -v
python3 --version
uv --version
gh auth status
```

If network access is unavailable or GitHub is not needed for the slice, note that
`gh auth status` was skipped.

Expected origin:

```text
git@github.com:clovis1122/job-analyzer.git
```

After the Python scaffold lands, extend this skill with project-specific checks
such as `uv run pytest`, formatting, and type checking.
