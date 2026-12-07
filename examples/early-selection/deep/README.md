# Reproduce the deep proposal-limit comparison

From the repository root, run the following with Python 3 and an authenticated Codex CLI. Choose a new output directory to preserve the recorded run. The second command makes fresh model calls after you inspect the first command's reviewer records for accidental attribution or private information.

```sh
python examples/early-selection/deep/run.py review scratch/early-selection
python examples/early-selection/deep/run.py judge scratch/early-selection
```

Each case has two reviewers per arm and a fresh judge per arm. The recorded run used Codex CLI 0.174.0-alpha.17, GPT-6.2 Sol, low reasoning, and at most four concurrent calls. Each call used an empty working directory, ephemeral mode, ignored user configuration, a read-only sandbox and a prompt prohibiting tools. Model inference used the configured provider. Outputs containing tool calls fail the run.

The `single` reviewer returns one record. The `multi` reviewer can return one to three mechanism-distinct records. Only the proposal instruction and response schema change between reviewer arms. Both judges get the same rubric, instructions, brief and a 170-word target, with their respective shuffled candidate texts. They receive no arm or reviewer labels. Candidate count can still suggest the arm.

Under each arm, `A.txt` through `D.txt` preserve the judge answers. The corresponding case directories hold raw individual reviewer outputs, the anonymized candidate packet, and the judge response. Each call records token usage, wall time and a SHA-256 hash of its prompt encoded as UTF-8. Timing includes CLI startup and reflects concurrent evaluation load. Model sampling and randomized packet order can change the results on repeat runs.
