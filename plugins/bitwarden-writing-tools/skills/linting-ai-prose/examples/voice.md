# Voice

## Mannered prose

Tell: personified code, "tapestry," metaphor nouns (substrate, wedge, north star, flywheel), rhetorical questions in body text.
Rule: no metaphor, personification, or rhetorical questions in body text.
Not a finding: established terms (heartbeat, handshake, race condition, memory leak). A question used as a heading, such as an ADR alternative titled "Why not Kafka?".

✗ "The sync engine is the beating heart of the client, choreographing a delicate dance with the server."
✓ "The sync engine pulls server changes on startup and on push, then overwrites local state."

## Forced contrast

Tell: "isn't just X, it's Y," "It is not X. It is Y," "No X. No Y. Just Z."
Not a finding: a contrast that separates real alternatives. In postmortems, keep real ruled-out causes and state them plainly.

✗ "This isn't just a refactor — it's a rethink of authorization."
✓ "This change moves permission checks from each controller into one authorization handler."

## Throat-clearing

Tell: "In today's landscape," "Let's dive in." Opening preamble or signposting.

✗ "In this section, we'll take a closer look at token refresh."
✓ (the sentence that follows) "Access tokens expire after one hour."

## Formal connectors

Tell: a sentence opens with Furthermore, Moreover, or Additionally.

✗ "Moreover, it is worth noting that the migration is idempotent."
✓ "The migration is idempotent."

## Chatbot wrappers

Tell: opening praise, a closing offer.

✗ "Great question! You're absolutely right… Hope this helps!"
✓ "Yes, the migration is safe to rerun. It checks for the column first."

## Redundant wrap-up

Tell: "Overall," "going forward." A closing summary.

✗ "In summary, this creates a cleaner approach that will serve the team well."
✓ `DELETE`. A summary the doc needs moves to a TL;DR at the top.

## Auto-applause

Tell: a closing line praising the design, such as "And that matters."

✗ "Every write now takes the same lock. And that matters."
✓ "Every write now takes the same lock."

## Colon reveal

Tell: a question or fragment staged to reveal its answer.

✗ "The root cause? A race condition. The fix? A single lock."
✓ "Two writers raced on the cache entry. A lock around the write fixed it."

## Staccato fragments

Tell: a run of one- or two-word fragments.

✗ "Type-safe. Concurrent. Built for scale."
✓ `DELETE`, or one sentence with only the claims the source supports.

## Tacked-on -ing clauses

Tell: a participle rider with a vague benefit: ", ensuring," ", highlighting," ", reflecting," ", contributing to," ", fostering."
Not a finding: a rider that states a mechanism or condition. Imperative "ensure" in an instruction is Vague action items.

✗ "The service caches responses for 60 seconds, ensuring optimal performance."
✓ "The service caches responses for 60 seconds."

## Padding

Tell: several words doing one word's job: "due to the fact that," "at this point in time," "in the event that," "in order to," "is able to," "a number of."
Rule: use the shorter wording only when the meaning, conditions, and certainty stay the same.
Not a finding: a longer phrase that carries a condition, a distinction, or a hedge the shorter one would lose.

✗ "Due to the fact that the index is rebuilt nightly, queries run slower between 02:00 and 02:30."
✓ "Because the index is rebuilt nightly, queries run slower between 02:00 and 02:30."

## Buzzwords

Rule: never use as filler: leverage, utilize, facilitate, seamless(ly), robust, comprehensive, streamline, empower, pivotal, journey, delve, multifaceted, intricate, meticulous(ly), crucial, enhance, "best practices," "at its core," "please note," "simply put," "it's important to note," "it's worth mentioning."
Not a finding: a listed word in its technical sense or inside a product or type name (robust statistics). "Best practices" standing in for a requirement is Best practices instead of criteria.

✗ "Leverage the SDK to seamlessly facilitate robust vault synchronization."
✓ "Call `client.sync()` to sync the vault."

## Copula avoidance

Tell: "serves as," "stands as," "functions as," "operates as," "boasts," "features" where "is" or "has" fits.
Not a finding: "features" as a noun.

✗ "The gateway serves as the single entry point and boasts built-in rate limiting."
✓ "The gateway is the single entry point and has built-in rate limiting."

## Em-dash joins

Rule: don't join clauses with em dashes, en dashes, or spaced double hyphens.
Not a finding: a dash inside a range or a compound term (02:00–02:30, read-only).

✗ "The migration runs at deploy time — no manual step is needed."
✓ "The migration runs at deploy time. No manual step is needed."
