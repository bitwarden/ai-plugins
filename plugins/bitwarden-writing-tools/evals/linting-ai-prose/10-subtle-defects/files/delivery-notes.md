# Delivery notes (read from the code on 2026-11-20)

- `DeliveryAttempt` rows record each delivery attempt: event id, receiver id, status, start and finish times.
- Timeout per delivery attempt: 10 seconds. Backoff: 30 seconds, doubling, capped at 1 hour. Maximum 12 attempts.
- One queue partition per receiver, so events for one receiver go out in commit order.
- The `Idempotency-Key` header is the event id. The service does not dedupe on its side: after a timeout the dispatcher sends the event again, even if the receiver processed the first delivery attempt. Receivers are expected to dedupe on the key.
- A receiver with no successful delivery attempt in 3 days is disabled and the org owner is emailed.
