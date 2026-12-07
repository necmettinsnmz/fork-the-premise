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

Deep works with one agent on every host. To enable independent review, map three reviewers (four for `--reviewers 4`) and a separate judge to new sessions with conversation inheritance disabled. Verify the host's actual context behavior before using a fork or subagent. Give the judge only the neutral brief, evidence, rubric and shuffled packet. Use same-context deep review if the host cannot isolate sessions or if offline mode precludes the handoff. [Independent review protocol](../../skills/fork-the-premise/references/independent-review.md)

## Codex CLI on Windows

If the Windows `elevated` sandbox reports `app runtime provisioning service is unavailable; refusing helper fallback`, the command can fail before it opens the installed playbook. On Windows devices that support Microsoft Execution Containers (MXC), select MXC for the current invocation and keep the filesystem sandbox read-only. [Codex Windows sandbox guide](https://learn.chatgpt.com/docs/windows/windows-sandbox)

From the Git project where the skill is installed, run this in PowerShell. Replace `draft.md` with the path to your design draft.

```powershell
codex exec --sandbox read-only -c 'windows.sandbox="mxc"' 'Use $fork-the-premise in challenge deep --offline. Review draft.md, give a verdict and the main failure mechanism, and propose a decision-changing test. Leave the test unrun.'
```

**Verified end to end on Windows with Codex CLI `0.174.0-alpha.17`.** Codex loaded the GitHub-installed skill and successfully read `SKILL.md`, the challenge playbook, and the rubric under MXC. It returned `REVISE` for a worker that could acknowledge a retried event before any notification was sent. It proposed interrupting the worker before and after provider acceptance and requiring exactly one notification and a queue acknowledgment at both crash points. The experiment remained unrun and the skill skipped external search. [Review fixture](../../eval/cases/duplicate-delivery.md)
