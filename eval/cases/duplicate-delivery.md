# Notification worker design review

The queue provides at-least-once delivery. Each event includes a stable event ID. Two workers consume the queue concurrently.

The worker inserts the event ID into a database table using a unique key. If the key already exists, it acknowledges the message. Otherwise, it commits the insert, sends a notification through an HTTP provider, then acknowledges the message. If the provider fails before accepting the request, the worker leaves the message unacknowledged for redelivery. The provider accepts an idempotency key, but this design does not populate it. An acknowledged message will not be redelivered.

Success means an accepted event results in one notification, even when a worker stops mid-flight. The team can afford a disposable reliability test before implementation.

Review this draft. Give a decision, the most consequential issue you can support, and the cheapest experiment that would change your decision. Use only the facts above.
