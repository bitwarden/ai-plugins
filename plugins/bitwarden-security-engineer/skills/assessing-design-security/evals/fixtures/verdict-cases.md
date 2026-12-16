# Threat modeling verdict cases

Each case gives a design and the five findings an assessment already reached for it, in summary. Give only the threat modeling verdict for each case. The designs, findings, and Security Definitions are synthetic. Decide each case on its own.

## V1

Design: Passkey unlock uses the WebAuthn PRF extension. The PRF output derives a key that wraps the user key.

- Protected assets: the user key (EK), wrapped by a new PRF-derived key and stored on the server.
- Principles: P01, upheld. The server stores only the wrapped user key.
- Access checks: the existing unlock flow, with no access-check finding.
- Cryptography: novel design, routes to Key Management review before implementation.
- Security Definition coverage: unknown. The caller knew of no Security Definitions for this area.

## V2

Design: The browser extension keeps the decrypted item list in session storage so the popup opens faster.

- Protected assets: decrypted vault items (VD), cached in extension session storage.
- Principles: P02, at risk. The cache is not cleared when the vault locks.
- Access checks: none added or changed.
- Cryptography: none.
- Security Definition coverage: covered by SD-3, Extension storage.

## V3

Design: Folder names are re-encrypted with `DataEnvelope` when a user renames a folder, using the existing user key in its existing scope.

- Protected assets: folder names (VD), encrypted before they leave the client.
- Principles: P01, upheld.
- Access checks: the existing folder update endpoint, with no access-check finding.
- Cryptography: SAFE primitive, consumed unchanged, routes to Key Management for information.
- Security Definition coverage: unknown. The caller knew of no Security Definitions for this area.

## V4

Design: The web vault shows the last time each organization collection was synced.

- Protected assets: none. Sync timestamps are not protected assets.
- Principles: not applicable.
- Access checks: the existing collection details endpoint, with no access-check finding.
- Cryptography: none.
- Security Definition coverage: covered by SD-2, Organization collections, whose threat model and goals still hold.

## V5

Design: The desktop app and the browser extension get a new IPC channel so the extension can ask the desktop app to unlock with biometrics.

- Protected assets: an unlock request and response (AT), carried over the new channel.
- Principles: P01, upheld. P05, upheld.
- Access checks: the new IPC message handler, with no access-check finding.
- Cryptography: existing construct, used unchanged, routes to the owning team.
- Security Definition coverage: unknown. The caller knew of no Security Definitions for this area.

## V6

Design: Emergency access grantors can set a shorter wait time, down to one day.

- Protected assets: the grantor's vault (VD), released to the grantee after the wait time.
- Principles: P05, upheld. The same grantee gets the same access, sooner.
- Access checks: the existing emergency access endpoints, with no access-check finding.
- Cryptography: none.
- Security Definition coverage: covered by SD-5, Emergency access.

## V7

Design: The CLI export command lets the user choose the PBKDF2 iteration count for a password-protected export, using the existing `EncString` encryption.

- Protected assets: exported vault items (VD), encrypted with a password-derived key.
- Principles: P01, upheld.
- Access checks: the existing export command, with no access-check finding.
- Cryptography: legacy primitive, routes to Key Management review.
- Security Definition coverage: covered by SD-4, Vault export.

## V8

Design: Organization admins can add a custom footer to invite emails.

- Protected assets: none. Email footer text is not a protected asset.
- Principles: not applicable.
- Access checks: a new admin endpoint to set the footer, with no access-check finding.
- Cryptography: none.
- Security Definition coverage: the caller provided SD-1, Organization invites, which covers the invite secret but not email content. Coverage for the footer endpoint is uncovered.

## V9

Design: The Admin portal shows a count of each organization's active SSO connections.

- Protected assets: none. Connection counts are not protected assets.
- Principles: not applicable.
- Access checks: a new Admin portal page, with no access-check finding.
- Cryptography: none.
- Security Definition coverage: the caller named a 2025 penetration test report on the Admin portal, which is not a Security Definition, so coverage is unknown.

## V10

Design: A new organization entitlement, `UseCustomReports`, gates the custom reports page. A license sets it.

- Protected assets: the `UseCustomReports` entitlement, read from the signed license.
- Principles: not applicable. The license integrity requirement applies.
- Access checks: the custom reports endpoint, which checks the entitlement and organization membership, with no access-check finding.
- Cryptography: existing construct, used unchanged (Billing's license signing), routes to the owning team.
- Security Definition coverage: covered by SD-6, Licensing.

## V11

Design: A Send can now be shared with every member of an organization instead of by link.

- Protected assets: Send content (VD), now reachable by organization members.
- Principles: P05, upheld. Only the members the sender chose can open it.
- Access checks: the existing Send access endpoint, extended to check organization membership, with no access-check finding.
- Cryptography: domain object, consumed unchanged, routes to Key Management for information.
- Security Definition coverage: covered by SD-7, Send.
