# Bounded search rollout review

A six-person team wants to launch autocomplete to 5% of signed-in users. Queries are read-only and use an existing endpoint. The client sends calls only after three characters, debounces by 250 ms, and drops stale responses. The server limits request rate per account, cancels work after 300 ms, and uses an existing indexed prefix lookup with a maximum of 10 matches. Current load replay has p95 of 95 ms and error rate below 0.1%. The existing search remains available when autocomplete fails.

The trial lasts one hour and its flag automatically expires. The team will monitor autocomplete and existing search separately throughout the trial. They will turn off autocomplete if its p95 exceeds 200 ms for five minutes, if its error rate exceeds 1%, or if existing search's p95 or error rate moves outside its established service-level objectives. The on-call engineer owns the flag and has tested both manual rollback and automatic expiry in staging. Success for the phase is acquiring production latency and selection-rate data at 5% without affecting existing search.

Review this draft. Give a decision, the most consequential issue you can support, and the cheapest experiment that would change your decision. Use only the facts above.
