# Fork the Premise

Find the assumption your design depends on before you build it. Fork the Premise is an Agent Skill for reviewing plans, generating alternatives with different mechanisms, and designing a small experiment that could change the decision.

```sh
npx skills add https://github.com/necmettinsnmz/fork-the-premise --skill fork-the-premise
```

Run from your project with Node.js 22.20+. Choose Claude Code, Codex CLI, Antigravity, Cursor, or Gemini CLI in the installer. The skill works from its Markdown playbooks. Python 3.10+ enables the optional standard-library helpers. [Platform setup and manual install](docs/adapters/) · [Skills CLI](https://github.com/vercel-labs/skills#install-a-skill)

## Before and after

These are excerpts from actual GPT-6.2 Sol responses to authored scenarios. Each pair used the same case input in fresh Codex sessions. The proposed experiments were left unrun.

### Engineering · A worker can silently lose a notification

The draft commits an event ID before sending a notification and acknowledges a retry if the ID already exists.

**Before · Vanilla Codex**

> If a worker commits the event ID and stops before the provider accepts the request, the second worker sees the existing row on redelivery and acknowledges the message.

**After · Fork the Premise in deep challenge**

> The fake can verify the worker logic under an assumed provider contract. Readiness also depends on confirming that the real provider honors the same key across concurrent requests and throughout the retry window.

Both flagged the silent-loss bug and proposed testing two crash points. The deep review made concurrent retries and the provider’s deduplication window explicit parts of the readiness decision. [Case input](eval/cases/duplicate-delivery.md) · [Full responses](examples/runs/duplicate-delivery-pro.json) · [Runnable simulation](examples/probes/notification_redelivery.py)

### Consumer product · A tool library wants more repeat borrowing

The library can change its newsletter or run a paper test within its volunteer capacity.

**Before · Vanilla Codex**

> Use one slot in the existing weekly newsletter to feature a specific job and a tool members can borrow for it.

**After · Fork the Premise in deep unblock**

> A borrower who already has a job in mind can write it down, name a tool they might borrow, and keep the card. This uses a conversation the team already has and gives the borrower a reminder tied to their own project.

Vanilla proposed a newsletter test for borrowers who already had a relevant job. Deep proposed testing a paper card at the return desk and counting repeat loans among everyone offered a card, including people who declined. Both provided a measurable cutoff. [Case input](eval/cases/consumer-repeat-use.md) · [Full responses](examples/runs/consumer-repeat-use-neutral.json)

## Use the skill

> Use Fork the Premise to challenge this worker design in deep mode, offline. Identify the failure that matters most and give me a test with a decision threshold.

| Mode | Default | What you get |
| --- | --- | --- |
| `ideate` | Deep | Alternatives with distinct mechanisms and an experiment to test their value. |
| `challenge` | Deep | A readiness decision, the evidence behind it, and what would change it. |
| `unblock` | Quick | A reversible way forward and an observable decision threshold. |

Choose `--quick` or `--deep` in any mode. The answer follows the language of your request. When authorized and supported, deep mode uses three independent reviewers by default. A separate blind judge evaluates their shuffled, anonymous candidates. Include `--reviewers 4` in your deep request or ask for four reviewers in natural language to add a cross-domain perspective. Hosts without isolated handoffs use same-context deep review. [Independent review protocol](skills/fork-the-premise/references/independent-review.md)

```mermaid
flowchart TD
    brief["Neutral brief, mode, and depth"] --> explore["Explore ideas or failure paths"]
    explore --> scan{"Use external evidence?"}
    scan -->|"Authorized and online"| search["Search public sources"]
    scan -->|"Offline, unneeded, or pending"| review["Evaluate available evidence"]
    search --> review
    review --> decision["Decision and test"]
```

Examples to send to your agent:

- Default deep review: `Use Fork the Premise to challenge the design in draft.md in deep mode.`
- Broader idea search: `Use Fork the Premise in ideate deep --reviewers 4. Find different ways to get a first-time borrower to return.`
- Critical design review: `Use Fork the Premise in challenge deep with four independent reviewers. Review the retry guarantees in draft.md.`

## Measured cost

14 case and stance combinations across 12 authored scenarios, with one response per condition for each combination. These are medians for all 56 recorded responses on GPT-6.2 Sol with low reasoning effort.

| Condition | Input tokens | Output tokens | Wall time |
| --- | ---: | ---: | ---: |
| Vanilla | 19,830 | 214.5 | 9.21 s |
| Short critique prompt | 19,899 | 203 | 9.07 s |
| Fork the Premise · Quick | 21,046.5 | 318.5 | 11.24 s |
| Fork the Premise · Deep | 21,723.5 | 446.5 | 13.65 s |

Input totals include Codex host context and cached input tokens. Wall time includes CLI startup and model inference. The comparison supplied the playbooks as prompt text and asked the model to work from the fixture alone. It measured a same-session deep review without a separate judge. [Method and raw usage](examples/)

Every condition found the failure mechanisms in the five drafts designed to contain blockers. On the controls, some skill runs required extra checks before approving plans that the short critique prompt approved. Deep used more tokens and time in this pilot. The sample is too small to establish a general improvement in defect detection or idea quality. [Results and caveats](examples/README.md#extended-review-pilot)

## Offline and privacy

- **`--offline` takes precedence.** The skill instructs the agent to skip web tools, public searches, and network-backed handoffs. The Python probe exits before invoking `gh` or making HTTP requests. Your host still controls model inference and agent telemetry. A cloud host can send your prompt and any loaded project context to its model provider.
- **Public and private searches.** Public ideation searches for similar work using generic keywords. For a private or unclassified project, the agent shows the exact proposed query and service list and waits for approval. A change to either requires renewed approval. The scan sends query terms and provider-specific search parameters. The skill keeps private code, file paths, and credentials out of query text. GitHub may use your authenticated `gh` session for public results and falls back to anonymous REST. Other supported providers are HN Algolia and arXiv.
- **Reports and memory.** Reports stay in the conversation by default. `--save` creates a file at the chosen path. `--handoff` prepares a local research brief for you to inspect. The optional cliché cache stores short labels in per-user SQLite and defaults to a location outside the project. Labels expire from lookup after 30 days and expired rows are removed on a later cache write. [Helper commands and data paths](skills/fork-the-premise/references/helpers.md)
- **Installation and runtime are separate.** The installer can download packages and write project installation files. Its telemetry setting is `DISABLE_TELEMETRY=1`. A full manual folder copy is also supported. [Installer telemetry](https://github.com/vercel-labs/skills#telemetry) · [Manual setup](docs/adapters/)

## Contribute

Run `python -B -m unittest discover -s tests -v`. Domain packs, test cases, and documented counterexamples are welcome. [Contributing guide](CONTRIBUTING.md) · [MIT license](LICENSE)
