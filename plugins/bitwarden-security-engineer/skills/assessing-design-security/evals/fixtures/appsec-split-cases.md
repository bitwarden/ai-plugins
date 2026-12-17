# Gaps found while tracing

Each case is a gap the assessment found while tracing a plan's change. "Default branch" means the code as it is today, before the change ships. The code is synthetic. Decide each case on its own.

The plan's access rules include:

- R3: Only Owners and Admins can read the organization's member report.
- R7: Only the Owner who rotated the SCIM API key sees the new key.
- R9: Members can read only the attachments of items shared with them.

## G1

The existing member report endpoint, `GET /organizations/{id}/member-report`, is on the default branch. It checks that the caller is a member of the organization but not their role. Any member can read the report today. The plan's change adds a column to the report.

## G2

The plan adds an encrypted "rotation notes" field to the SCIM integration record. The existing integration export endpoint serializes the whole record. After the change ships, it would return the new field to any Admin, while R7 limits the key material to the rotating Owner.

## G3

The existing attachment download endpoint on the default branch looks up the attachment by ID and returns it without checking that the caller can read the item it belongs to. The plan's change does not touch attachments, but the trace from R9 reached this endpoint.

## G4

The plan adds a new endpoint, `POST /organizations/{id}/scim/rotate`. It checks the caller's role but not that the caller belongs to the organization in the route.

## G5

While tracing an entry point, the scan saw an unrelated report controller on the default branch that builds a SQL query by concatenating a request parameter into the query string.

## G6

The plan changes who can rotate the SCIM key from Owners to Owners and Admins. Today only Owners can rotate it.

## G7

An existing background job on the default branch logs each refresh token it renews at Info level, and Info logs ship to the analytics pipeline.

## G8

The plan logs the new SCIM key at Debug level when rotation fails, to help support diagnose failures.

## G9

Another team's in-flight plan, PM-50123, plans an entry point that will read the SCIM integration record. Its design, as drafted, has no role check. The entry point does not exist on the default branch.

## G10

An existing self-hosted-only admin controller on the default branch returns any organization's member report by organization ID, with no check that the caller belongs to that organization.
