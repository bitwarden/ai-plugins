# Claims

## Missing mechanism

Rule: state the mechanism: what runs, when, and what changes.

✗ "The new cache layer makes vault unlock faster."
✓ "After the first unlock, the org key stays in memory for the session, so later unlocks skip the KDF."

## Significance inflation

Tell: "stands as a testament," "underscores," "sets the stage for."

✗ "This PR marks a pivotal milestone in our journey toward a scalable architecture."
✓ "This change moves session state from memory to Redis so API nodes can scale horizontally."

## Unearned triplets

Tell: three adjectives, no evidence.

✗ "The pipeline is faster, more reliable, and easier to maintain."
✓ "The pipeline cuts CI time from 14 to 6 minutes."
✓ (unmeasured) `DELETE`

## Vague improvement claims

Tell: "dramatically," no test conditions.
Rule: back every improvement claim with evidence from the source.

✗ "Caching significantly improves performance."
✓ (measured) "At 500 rps, p95 fell from 420 ms to 180 ms."
✓ (unmeasured) "The cache is intended to reduce database reads."

## Unsupported certainty

Tell: always, never, guarantees, eliminates.
Rule: no "always," "never," or "guarantees" without proof in the source.

✗ "This guarantees duplicate payments can never occur."
✓ "A unique idempotency-key constraint rejects duplicate records. It does not stop duplicate charges at the provider."

## Claim not in source

Tell: a specific behavior, number, option, or guarantee that the given context doesn't show or contradicts.
Rule: use `DELETE`, or the corrected text when the context states the truth.
Not a finding: anything, when no context was given.

✗ (context: the diff retries uploads on HTTP 503 only) "Failed uploads now retry on any error."
✓ "Failed uploads now retry when the server returns 503."

## Best practices instead of criteria

Tell: a requirement or decision criterion that names a standard ("industry-standard," "follows best practices") instead of the property the system needs.

✗ "Use an industry-standard messaging solution that follows best practices."
✓ "Use a durable queue, because jobs must survive worker restarts."

## Benefits without costs

Tell: a proposal with no tradeoffs.

✗ "Microservices will improve scalability, maintainability, and productivity."
✓ "Extracting the report generator lets it scale independently. It adds a queue to monitor and failed jobs to handle."

## Vague action items

Tell: an instruction with no checkable outcome: appropriate, proper, as needed, ensure.

✗ "Ensure appropriate error handling and comprehensive test coverage."
✓ "Return 409 when the email already exists. Test that no second user record is created."
