# Contribute to Fork the Premise

Use English for project files. Include a short example showing how the change affects the agent's decision or the helper's behavior. Behavior changes are easiest to review with the input, output, and a concrete failure mode.

Run the dependency-free tests from the repository root.

```console
python -B -m unittest discover -s tests -v
```

For a new domain pack, copy the structure of [consumer.json](skills/fork-the-premise/assets/domains/consumer.json). Use a lowercase hyphenated filename that matches its `id`, keep `version` at `1`, and supply five distinct axes that can vary independently. Add original cards, concrete seeds, transferable mechanisms, and an experiment that tests behavior in that domain. Check contributions with a fixed draw.

```console
python skills/fork-the-premise/scripts/local.py draw --domain indie-games --domains-dir path/to/packs --seed 17
```

For evaluation contributions, declare the expected result and disqualifying evidence before running cases. Include sound and flawed controls, keep post-decision evidence out of model inputs, and document the model, host, stance, and tool access. Submit public or authored material that can be shared under its applicable terms. Include exact primary-source links for research claims.
