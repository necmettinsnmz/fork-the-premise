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

## Independent deep review in Codex CLI

Install for your user account if you want to invoke the skill from any project, then start a new Codex session.

```sh
npx skills add https://github.com/necmettinsnmz/fork-the-premise --skill fork-the-premise -a codex -g
```

On Codex CLI `0.174.0-alpha.17`, run `codex features list` to check for `multi_agent_v2`. If your build lists that feature, pass `--enable multi_agent_v2` for a single invocation. To keep it enabled across CLI sessions on that build, add `multi_agent_v2 = true` under `[features]` in your user `~/.codex/config.toml` and start a new session. Reuse the existing `[features]` section if present. Feature names can vary by CLI version. [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

Run these PowerShell examples from a directory containing the public design you want reviewed. Replace `draft.md` with its path. They use MXC on Windows and allow delegation for the supplied material. If your sandbox works without MXC, omit the `windows.sandbox` override.

```powershell
codex exec --enable multi_agent_v2 --sandbox read-only -c 'windows.sandbox="mxc"' 'Use $fork-the-premise in challenge deep. Review draft.md. You may delegate this public material to fresh agent sessions. Skip external searches.'
codex exec --enable multi_agent_v2 --sandbox read-only -c 'windows.sandbox="mxc"' 'Use $fork-the-premise in challenge deep --reviewers 4. Review draft.md. You may delegate this public material to fresh agent sessions. Skip external searches.'
```

The first request calls for three independent reviewers. The second adds a fourth. Both use an additional judge in a fresh session. The judge receives the neutral brief, evidence, rubric and shuffled candidate records with reviewer identities removed. Check the final response for the number of reviewers that actually completed and whether the separate judge ran. If fresh handoffs are unavailable, the skill reports same-context review. With `--offline`, the skill allows only local handoffs, including local inference for delegated calls. The examples explicitly skip external searches while allowing Codex model calls.

### Verified Windows runs

Both requests completed on Windows with Codex CLI `0.174.0-alpha.17` and the [GitHub-installed user-scope skill at `36a40ca`](https://github.com/necmettinsnmz/fork-the-premise/commit/36a40cad1987b38876789d434a1713e6cb608aab). Codex read the installed playbooks, started each reviewer and judge with conversation inheritance disabled, and ran the installed `blind_packet.py` to shuffle and anonymize the findings.

| Request | Design reviewed | Completed reviewers | Separate blind judges |
| --- | --- | ---: | ---: |
| `challenge deep` | Whether checking for `SKILL.md` proves that an agent followed the playbook | 3 | 1 |
| `challenge deep --reviewers 4` | Whether one recorded response time is enough to enable caching by default | 4 | 1 |

The reviews proposed follow-up experiments and left them unrun.

## Codex CLI on Windows

If the Windows `elevated` sandbox reports `app runtime provisioning service is unavailable; refusing helper fallback`, the command can fail before it opens the installed playbook. On Windows devices that support Microsoft Execution Containers (MXC), select MXC for the current invocation and keep the filesystem sandbox read-only. [Codex Windows sandbox guide](https://learn.chatgpt.com/docs/windows/windows-sandbox)

From the Git project where the skill is installed, run this in PowerShell. Replace `draft.md` with the path to your design draft.

```powershell
codex exec --sandbox read-only -c 'windows.sandbox="mxc"' 'Use $fork-the-premise in challenge deep --offline. Review draft.md, give a verdict and the main failure mechanism, and propose a decision-changing test. Leave the test unrun.'
```

**Verified end to end on Windows with Codex CLI `0.174.0-alpha.17`.** Codex loaded the GitHub-installed skill and successfully read `SKILL.md`, the challenge playbook, and the rubric under MXC. It returned `REVISE` for a worker that could acknowledge a retried event before any notification was sent. It proposed interrupting the worker before and after provider acceptance and requiring exactly one notification and a queue acknowledgment at both crash points. The experiment remained unrun and the skill skipped external search. [Review fixture](../../eval/cases/duplicate-delivery.md)
