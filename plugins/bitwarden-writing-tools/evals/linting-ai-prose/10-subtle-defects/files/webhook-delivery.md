# Webhook delivery

## Delivery attempts

Delivery attempts are how the service delivers webhooks.

The dispatcher makes a delivery attempt for each event as soon as the event is committed. If the receiver does not answer with a 2xx status within 10 seconds, the send try is marked failed and the dispatcher schedules another dispatch after a backoff.

Backoff starts at 30 seconds and doubles after each failure, up to 1 hour.

## Ordering

The retry queue isn't just a buffer. It's the thing that gives each receiver its own ordering.

Events for one receiver are delivered in commit order. Events for different receivers are independent.

## Duplicates

Each event carries an `Idempotency-Key` header. The service guarantees a receiver never gets the same event twice.

## Open questions

It might possibly be worth considering whether the cap of 12 attempts could perhaps be raised for paying plans.

A receiver with no successful delivery attempt in 3 days is disabled, and the org owner gets an email.
