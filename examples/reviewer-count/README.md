# Two versus four independent reviewers

The four-reviewer arm reuses the two archived multi-proposal reviewers on each of the [same four tasks](../early-selection/tasks.json). Two fresh contexts add counterexample and cross-domain transfer lenses. All four can supply one to three distinct records. The cards, reviewer format, synthesis rubric and final-answer target stay fixed. A new synthesis judge receives the shuffled pool. The other three arms retain their previous final answers. All inference used GPT-6.2 Sol with low reasoning, including the adapted Gemini prototype. External searches are disabled by instruction.

Two fresh outer evaluations per task compare the four anonymous answers, with reversed presentation order in the second evaluation. A rank of one is best; ties are allowed. These are two judgments of one set of answers. Reviewer count, the added lens identities, and a new synthesis draw vary together. The pilot cannot isolate the effect of headcount alone or establish a population win rate.

[Run procedure](run.py) · [Four-reviewer records](four/) · [Evaluator records and keys](judgments/)

| Task | Two reviewers | Four reviewers | Adapted prototype | Short prompt |
| --- | --- | --- | --- | --- |
| A | 4 / 3 | 2 / 2 | 1 / 1 | 3 / 4 |
| B | 2 / 1 | 3 / 3 | 1 / 2 | 4 / 4 |
| C | 3 / 3 | 1 / 2 | 2 / 1 | 4 / 4 |
| D | 3 / 3 | 1 / 1 | 2 / 4 | 3 / 2 |

Output tokens across generation and synthesis for all four tasks: 4,898 for two reviewers and 9,067 for four (including the reused reviewer outputs in each arm). Outer evaluation excluded.
