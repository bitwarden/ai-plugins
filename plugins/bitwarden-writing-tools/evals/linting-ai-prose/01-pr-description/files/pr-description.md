## Summary

This PR introduces a robust, comprehensive overhaul of how we handle organization invite links — a change that will empower admins going forward.

Invite tokens now expire after 15 minutes, ensuring a seamless and secure experience for everyone.

<!-- Editor: delete the Deployment section before publishing. -->

## Changes

- Adds an `ExpiresAt` column to `OrganizationInvite` and a migration that backfills existing rows.
- Utilizes the existing `TimeProvider` in order to compute expiry, so tests can freeze the clock.
- Wraps the invite email send in the existing `RobustRetryPolicy`, which retries twice on SMTP timeouts.
- The invite flow is now faster, safer, and more maintainable.

## Deployment

Run the migration before deploying the API:

```bash
dotnet ef database update --project src/Infrastructure
```

To confirm the backfill, run `invite-audit --comprehensive` and check that no row has a null `ExpiresAt`.

Self-hosted operators MUST run the migration before upgrading, or accepting an invite returns HTTP 500.

Invite emails still go out through Journey Builder, and this PR does not change the email template.

Tracking issue: https://github.com/acme/server/issues/4821

Let me know if you have any questions. Hope this helps!
