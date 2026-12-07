# Blind workflow comparison

These two tasks concern decisions in this repository. Case A asks how to review the usefulness and novelty of ideas on a limited volunteer budget. The budget and already-considered ideas are test assumptions. Case B asks whether the concurrent timings from the existing pilot can select a default for an individual user.

Each workflow received the same English case once. All model calls used GPT-6.2 Sol at low reasoning effort in fresh Codex CLI sessions. The target length was 170 words. Model inference used the host service. The arms worked from supplied evidence without live searches.

| Key | Method |
| --- | --- |
| base | One call with the repository's short critique prompt. |
| new | Two separate reviewers, each proposing a leading finding or candidate. A third session evaluated their anonymized, shuffled records. Case A reviewers received the expanded engineering pack. |
| gem | The personal Antigravity prototype's deep workflow ran from a temporary copy. A host adapter implemented its four isolated lenses, schema-constrained outputs and separate judge with Codex calls. It retained candidate shuffling. English output, a disabled external probe and disabled research handoff allowed the same tasks to be compared. The answer used for comparison was the judge's standalone summary. |

For each case a separate evaluator received the brief, the scoring criteria and three answers in randomized order under anonymous labels. It received no method key or earlier conversation. The [ideation record](A.json) and [review record](B.json) include the exact inputs, assessment and key. Counts and rankings are that evaluator's judgments. The same model family generated and evaluated the answers, and style may reveal clues about their origins.

The comparison tests these workflows on two repository decisions. It does not test native Gemini inference, individual users' prior knowledge, real-world outcomes or statistical superiority. The cases have different reviewer budgets across workflows. There was one sample and one evaluator per case.

| Task | First | Second | Third |
| --- | --- | --- | --- |
| A, feasible mechanisms | Adapted prototype (5) | New deep (2) | Short prompt (1) |
| B, consequential findings | Adapted prototype (3) | Short prompt (3) | New deep (2) |

In A, the evaluator credited the prototype's wording control and single-rule toggle, while noting that using every proposed check each week would exceed the time budget. New deep added a calibration exercise to paired review. In B, all three identified contention. The prototype and short prompt also examined timing variability. The prototype won the tiebreak on how it weighted cold and warm use. The new arm requested one leading candidate per reviewer, which narrowed its opportunity to surface several distinct findings. Changing the mechanism pack and the review process together prevents attributing the differences to either change alone.
