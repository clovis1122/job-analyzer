# Cross-Agent Compatibility

This repo is exercised by three coding-agent CLIs: Claude Code, OpenAI Codex CLI, and pi (Mario Zechner's `@mariozechner/pi-coding-agent`). Each agent has its own preferred config directory and hook system, but skills and shell-style hooks can be shared. This doc captures the compatibility scaffold and what each agent looks for.

## Tested versions

| Agent | Version (verified locally) | Skill format | AGENTS.md native | Hook system |
|---|---|---|---|---|
| Claude Code | 2.1.119 | Anthropic Agent Skills (`SKILL.md` + frontmatter) | yes | shell commands in `.claude/settings.json` (`hooks` block) |
| Codex CLI | 0.125.0 | Anthropic Agent Skills (`SKILL.md` + frontmatter) | yes | shell commands in `.codex/config.toml` (`[hooks.<event>]` blocks); project-local hooks require trust |
| pi | 0.70.2 (`@mariozechner/pi-coding-agent`) | Anthropic Agent Skills (`SKILL.md` + frontmatter; lenient about violations) | yes (`--no-context-files` to disable) | JS extension API (`pi.on("tool_execution_start", ...)` etc.) — different paradigm, deferred to a follow-up |

## Canonical skill store: `.agents/skills/`

All shareable skills live at `.agents/skills/<name>/SKILL.md`. Pi reads this path natively. The other two agents reach it via relative symlinks at the locations they expect:

```
.claude/skills  ->  ../.agents/skills
.codex/skills   ->  ../.agents/skills
.pi/skills      ->  ../.agents/skills
```

Pi also reads `.agents/skills/` directly without the symlink, so the `.pi/skills` link is redundant but kept for consistency.

A skill written once is discoverable by every agent. Don't duplicate skill content across `.claude/skills/`, `.codex/skills/`, or `.pi/skills/`; everything goes in `.agents/skills/`.

## Hooks

No project-local hooks are configured in the baseline. Add hook configs only when
there is Python/uv-native tooling to run consistently across agents.

## AGENTS.md handling

All three agents load `AGENTS.md` automatically at session start. `CLAUDE.md` is also picked up by Claude Code and is currently a one-line alias to `AGENTS.md`. There's nothing to do here beyond keeping `AGENTS.md` accurate.

## Trust gating (Codex-specific)

Codex disables project-local config, hooks, and exec policies in untrusted projects. Skills still load. To enable hooks for a clone of this repo, mark it trusted in `~/.codex/config.toml`:

```toml
[projects."/abs/path/to/this/repo"]
trust_level = "trusted"
```

Codex also surfaces an "External migration" prompt that may suggest importing detected Claude Code config; that prompt is informational, not required.

## Symlink portability

The symlinks are committed to git as relative paths (`../.agents/skills`). On macOS and Linux they Just Work. On Windows they require Developer Mode (since Windows 10 1703) or admin privileges; if a Windows user can't enable that, copy `.agents/skills/` into the agent-specific skills directory.

## Adding a new skill

See `docs/skills.md` (planned: project skill conventions issue). Until that lands, the short form: create `.agents/skills/<name>/SKILL.md` with valid Anthropic Agent Skills frontmatter (`name`, `description`); each agent will discover it through its respective path.

## Updating Hook Surfaces

When adding hook behavior, document which agents are supported and keep the
agent-specific config files aligned.
