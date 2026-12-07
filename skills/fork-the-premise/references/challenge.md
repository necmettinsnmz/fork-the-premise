# Challenge a draft

1. State the decision and the strongest evidence for its current design. Review the actual draft, code, or spec. Identify the load-bearing assumption and distinguish explicit constraints from assumptions.
2. Ask what concrete failure would occur within 14 days. Tie the causal sequence to a file/line, draft section, or directly observed fact. In quick mode, focus on the strongest credible failure and what would disprove it. In deep mode, separately test assumptions, boundary cases, and the main contradiction. Use a targeted TRIZ principle when the contradiction matters.
3. Classify consequential risks. A **Tiger** has evidence and meaningful impact. A **Paper Tiger** has weak evidence or an adequate mitigation. An **Elephant** is an omitted structural question such as ownership, incentives, or an unhandled fallback. Explain what turns an uncertain risk into a blocker.
4. Return **READY** if no material blocker remains in the reviewed scope. Return **REVISE** when a concrete repair can preserve the goal and approach, even if shipping must wait. Use **RETHINK** when the goal or approach depends on a failed premise or on decisive evidence still missing. For every critical objection, include a falsification probe and the threshold that would change the verdict. Offer alternatives only if they change the decision.

Good probe: Deliver the same synthetic event twice to a disposable local fixture. If two user notifications are recorded for one event ID, revise the design before shipping. Record the count if this was actually run.
