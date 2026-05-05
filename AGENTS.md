# Agent Development Rules

These rules apply to all agentic development work in this repository.

## Before Any Code

Before editing any non-test file, post each of these as a chat-visible artifact. The artifact itself is the proof; reviewers and future agents should be able to skim a session transcript and see all five.

1. **Linked issue.** The GitHub issue URL for this slice. If none exists, run `/distill-issue` (or open one manually) before continuing.
2. **Branch.** A `git status` excerpt confirming you are on a feature branch, not on `main`. Use `/start-slice --issue <n> --slug <kebab>` to refresh main, branch into a worktree, install, and run preflight in one step.
3. **Preflight.** Output confirming `gh` auth where needed, git remote configuration, the active branch, and Python/uv tool availability.
4. **Failing test (RED).** Test output that names the new test and shows it failing before any non-test source edit.
5. **Architecture and plan check.** One line confirming `docs/architecture.md` and `docs/development-plan.md` were skimmed for conflicts with this slice. If there is a conflict, call it out before editing and update the affected doc in the same PR.

If you cannot produce one of these, stop and ask. Skipping silently is the failure mode this list exists to prevent.

## Required Reading

Before making code, test, tooling, or architecture changes, read:

- [docs/architecture.md](docs/architecture.md)
- [docs/development-plan.md](docs/development-plan.md)

If a task conflicts with those documents, call out the conflict before editing. If the task changes architecture, update the architecture document in the same PR.

## 1. Scope Sessions And PRs Sanely

- Define the slice before changing code.
- Keep each session and PR focused on one coherent outcome.
- Default to one issue per PR and one PR per issue.
- If an issue must be split across multiple PRs, document the sequence in the issue before opening follow-up PRs.
- If multiple tiny issues must be bundled, document why in the PR body and keep the bundle within one coherent slice.
- Do not bundle unrelated refactors, framework churn, or opportunistic cleanup into feature work.
- If the scope needs to change, state the new scope explicitly before continuing.

## 2. Enforce A Quality Baseline

- Keep linting and type checks opinionated.
- Treat lint/type failures as blockers, not suggestions.
- Prefer explicit domain types over loose structural objects when behavior matters.
- Do not weaken lint, type, or test settings to make a change pass.
- Avoid untyped dictionaries and broad `Any` annotations where a dataclass, Pydantic model, TypedDict, or protocol would make behavior clearer.
- Any unavoidable type escape must be narrow, local, and justified by nearby validation or platform constraints.

## 3. Protect The Core Workflow With One Foundational E2E Test

- Maintain at least one end-to-end integration test that exercises the main job-description extraction workflow.
- The test should catch total product derailments even when lower-level tests pass.
- Keep the foundational E2E test stable, deterministic, and independent of paid/network model calls.
- Use fake or fixture-backed adapters where needed.

## Test Placement

- Colocate narrow unit and domain tests with the source module or keep them under `tests/`, following the structure chosen by the Python scaffold.
- Keep integration, fixture, contract, tooling, and browser E2E tests in `tests/` or `e2e/`.
- When adding domain behavior, start red/green/refactor next to the model, value object, policy, or domain service being changed.
- Do not move shared fixtures into `src`; fixtures remain test harness assets.

## 4. Use PR Discipline

- Always open PRs against an upstream branch.
- Require CI green checks before merging.
- Keep CI aligned with local commands for lint, type checks, tests, and the foundational E2E path.
- Do not merge work that bypasses failing checks unless there is an explicit documented exception.
- Use Conventional Commits for all commit subjects.
- Include a high-signal commit body with a second `-m` for non-trivial changes so future `git blame` readers can understand intent and tradeoffs.
- Include GitHub references in non-trivial commit bodies once known: `Issue: #<number>` and `PR: #<number>`.
- Do not amend commits during normal PR work. Add follow-up commits for PR metadata, review fixes, and corrections so the development history stays inspectable.

## 5. Respect Software Fundamentals

- Code quality still comes from fundamentals: clear boundaries, cohesive modules, low accidental complexity, useful tests, readable names, and simple data flow.
- Static metrics and LLM reviews are evidence, not substitutes for engineering judgment.
- Be self-aware about your skillset and uncertainty. When making a claim about architecture, language semantics, security, or testing, back it with evidence from the repo or call out the gap.
- Prefer boring, explicit designs over clever abstractions until the domain proves the need.

## Project-Specific Direction

- This project is domain-first. Keep domain logic independent of framework, filesystem, network, GitHub, and model-provider details.
- Keep web route/page files as thin screens. Put reusable UI and non-trivial presentation behavior in modular components, and test those components when behavior, state, or conditional rendering matters.
- Use fake adapters for tests before wiring real infrastructure or live model providers.
- Keep extraction schemas explicit and validated at the application boundary before returning JSON to users.
- Treat live model calls as adapter behavior. Normal tests should use deterministic fakes or recorded fixtures unless a task explicitly asks for a live contract check.
- Cross-agent compatibility (Claude Code, Codex CLI, pi) is captured in [docs/agent-compat.md](docs/agent-compat.md). Shared skills live at `.agents/skills/`; each agent reaches them through a relative symlink.
- Skill authoring conventions (frontmatter, naming, validation, review checklist) live in [docs/skills.md](docs/skills.md). Use Anthropic's `skill-creator` to scaffold new skills under `.agents/skills/<name>/`.
