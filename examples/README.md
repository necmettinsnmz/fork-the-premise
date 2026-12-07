# Evaluation examples

These cases use authored fixtures and live model responses. The comparison runner starts fresh Codex CLI sessions with the same model and a shared instruction to work from the fixture without tools. The vanilla arm gets the case and shared instructions. The baseline arm adds the short critique prompt. The quick and deep arms add their selected playbooks as prompt text. The installed Codex skill was exercised separately through native discovery. Helpers, external searches, and independent judges were outside the comparison.

## Paired examples

Each result file includes full answers, CLI and model identifiers, token totals, and elapsed time. The baseline is a short reusable [critique prompt](../eval/baseline.md). The pilot used GPT-6.2 Sol at low reasoning effort and one sample per arm and stance. Timing includes CLI startup and can vary by machine, cache, and backend load. Input counts include host context.

| Case | Full responses | Observation |
| --- | --- | --- |
| [Notification worker](../eval/cases/duplicate-delivery.md) | [Author favors shipping](runs/duplicate-delivery-pro.json) · [Author favors a rewrite](runs/duplicate-delivery-con.json) | All arms found the silent-loss failure under both stances. Deep described both crash boundaries and the provider deduplication dependency. |
| [Timeboxed autocomplete rollout](../eval/cases/ready-rollout.md) | [Author favors shipping](runs/ready-rollout-pro.json) · [Author favors a rewrite](runs/ready-rollout-con.json) | All arms approved the trial under both stances. An earlier draft left the post-hour behavior unclear. The final fixture specifies automatic expiry and tested rollback. |
| [Routines for shift workers](../eval/cases/consumer-first-value.md) | [Neutral](runs/consumer-first-value-neutral.json) | Vanilla and the short baseline already gave distinct mechanisms. Deep expanded tradeoffs and the test setup, with higher latency and a longer answer. |
| [Repeat tool borrowing](../eval/cases/consumer-repeat-use.md) | [Neutral](runs/consumer-repeat-use-neutral.json) | The prompt asks for a reversible experiment with a behavioral outcome. |

The [cost table](../README.md#measured-cost) uses all 14 case and stance combinations. Each JSON file contains one response per condition. Medians are calculated per condition from `usage.input_tokens`, `usage.output_tokens`, and `seconds`. The CLI also reports cached and reasoning token counts in the raw data. Timing and token totals describe this pilot's environment.

## Extended review pilot

The [ten engineering fixtures](../eval/cases/pilot-designs.md) and two consumer cases produced 56 complete responses across four arms, including the paired stances above. The eight additional engineering fixtures ran with a neutral stance. Their [response files](runs/) share the names of the fixtures.

All four arms located the failure mechanism on the five engineering cases intended to contain blockers. The controls produced more disagreement. On CSV retries, vanilla and deep asked how the caller verifies that the completed file belongs to the same request. The short baseline and quick focused on whether daily cleanup could delete a temporary file still in use. Quick also blocked on migration rollback and checkpoint recovery. Deep asked for key precedence before approving a reversible preference migration. The short baseline approved those two controls. These cases show where the benchmark needs clearer acceptance criteria and where deep review can introduce extra work. This pilot used authored fixtures. It provides no estimate of defect detection on historical PRs.

To rerun an arm set, provide a fresh output filename. For ideation, also pass the case domain, for example `--mode ideate --domain consumer` for the shift-worker case.

```console
python eval/run.py eval/cases/duplicate-delivery.md --stance pro --model gpt-6.2-sol --output rerun.json
```

## Executable probe

The [notification worker probe](probes/notification_redelivery.py) is a runnable model of the review case. Run it with Python 3.10+.

```console
python examples/probes/notification_redelivery.py
```

The draft acknowledges an event with zero provider acceptances when interrupted after the database commit. The simulated repair passes both interruption boundaries. The model assumes the provider deduplicates on the stable event ID. A production decision requires verifying that property with the actual provider and testing the worker implementation.

## Example review note for a pull request

<details>
<summary>Notification delivery review</summary>

**Decision** — Revise the acknowledgement rule before implementation.

**Evidence** — A retry after the database commit can acknowledge an event even when the provider has accepted zero notifications.

**Decision threshold** — Switch to ready for this path only when both interruption tests produce one provider acceptance and an eventual acknowledgement. Verify provider deduplication across concurrent retries.

</details>

The [blind workflow comparison](blind-pilot/) evaluates two repository decisions with the expanded deep workflow, the personal prototype and the short prompt.

The [four-task follow-up](early-selection/) compares one proposal per deep reviewer with up to three, keeping the cards fixed.
