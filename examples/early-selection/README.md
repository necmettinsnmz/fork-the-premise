# Does early selection limit deep review?

Four decisions from this repository were evaluated using the same [task text](tasks.json) in all four arms. A and B repeat the earlier blind pilot. C and D are additional maintainer scenarios, with explicit assumptions in their briefs. Each arm generated one final answer per task.

The [control skill snapshot](control-skill.zip) preserves the pre-change package. Its protocol already allowed multiple records. The *executed control* reproduced the previous pilot's instruction and schema requiring one leading record per reviewer. The treatment allowed one to three distinct records. The active skill differs from the snapshot only in the independent-review instructions. No cards changed.

Both deep arms used two fresh reviewers and one fresh synthesis judge. All calls used GPT-6.2 Sol with low reasoning. Both arms used the same briefs, lenses, assets, rubric and 170-word final answer target. Each synthesis judge got shuffled, unattributed candidates. The [deep records and runner](deep/) preserve candidate text, final answers and usage. The [short prompt](../../eval/baseline.md) got one call per task. The [prototype](prototype/) used the personal Antigravity workflow adapted to the same backend: four separate lenses and a fifth judge, English output, no external search or research handoff. The prototype answer was its judge's summary. This comparison did not run native Gemini inference.

## Results

Each cell gives final-answer rank from two separate evaluator sessions. Lower ranks are better; tied answers can share a rank. The evaluators got anonymous answers in randomized order and then reversed order, task-specific criteria and no method key. One generation per arm was judged twice. The two evaluations therefore measure sensitivity to judgment and order, not repeatability of generation.

| Task | Short | Prototype | Single | Multi | Records sent to synthesis, single → multi |
| --- | --- | --- | --- | --- | --- |
| A. Distinguish useful ideas from repackaging | 3 / 2 | 1 / 1 | 4 / 4 | 2 / 3 | 2 → 4 |
| B. Use concurrent timings to select a solo default | 4 / 3 | 2 / 1 | 3 / 4 | 1 / 2 | 2 → 2 |
| C. Verify installed playbook use on another host | 4 / 4 | 1 / 1 | 3 / 3 | 2 / 2 | 2 → 4 |
| D. Verify private and offline search behavior | 1 / 1 | 4 / 3 | 1 / 2 | 3 / 4 | 2 → 2 |

The multi arm outranked the single arm in both assessments of A, B and C, and ranked lower in both assessments of D. Only A and C actually expanded the pool. In C, comparing two pinned revisions on the same prompt gave an observable change attributable to playbook content. In A, the second mechanism used evidence of real usage, but reviewers found the procedure for collecting it underspecified. Prototype summaries won both ideation tasks. In D the short answer made the observable requirement especially clear: both outbound paths must stay silent throughout each blocked case.

These results support allowing additional distinct proposals when a reviewer has them. They do not establish that early pruning explains the overall gap. B improved and D worsened with identical candidate counts. Independent sampling, wording, synthesis and evaluator preferences can affect ranks. Some answers retain internal candidate labels, so style could provide clues even with method names hidden. No human novelty or downstream outcome was measured. [Evaluator instructions](judge.py) and [unblinded assessments](judgments/) are included.
