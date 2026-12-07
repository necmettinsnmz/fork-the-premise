# Platform installation

Install the same [skill folder](../../skills/fork-the-premise/) on each host. Run the GitHub install command from your project directory.

```sh
npx skills add https://github.com/necmettinsnmz/fork-the-premise --skill fork-the-premise
```

Use `-a AGENT` to select a platform or `-g` for user scope. To install from a checkout, pass its path in place of the GitHub URL. The installer may write its own project lock file. Set `DISABLE_TELEMETRY=1` in the installer environment to opt out of its usage reporting. [Skills CLI telemetry](https://github.com/vercel-labs/skills#telemetry)

For manual installation, copy the entire `skills/fork-the-premise` directory to the project path below. Start a new agent session if the installed skill has not appeared. All hosts can start with the same natural-language request.

> Use Fork the Premise to challenge this design in deep mode, offline. Identify the most consequential assumption and give me a test with a decision threshold.

| Client | Installer ID | Manual project directory | Invocation |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude-code` | `.claude/skills/` | `/fork-the-premise challenge deep --offline` |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `codex` | `.agents/skills/` | `$fork-the-premise challenge deep --offline` |
| [Antigravity](https://antigravity.google/docs/migration/workflows-to-skills/) | `antigravity` or `antigravity-cli` | `.agents/skills/` | `/fork-the-premise challenge deep --offline` |
| [Cursor](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | `cursor` | `.agents/skills/` | Select the skill from the slash picker or use the natural-language request |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini-cli` | `.agents/skills/` | Use the natural-language request and confirm activation if prompted |

Deep works with one agent on every host. Claude Code's `context: fork` is a host extension. Codex and Antigravity can use native isolated tasks when enabled and authorized. Check what context a host passes forward before describing its result as independent. The shared skill uses standard frontmatter across all installations.
