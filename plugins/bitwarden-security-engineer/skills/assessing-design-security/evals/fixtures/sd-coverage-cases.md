# Security Definition coverage cases

Each group states which Security Definitions the caller provided, then lists findings from the assessment. The definitions and findings are synthetic. Decide each finding on its own.

## Group A: the caller provided three Security Definitions

- **SD-1, Organization invites.** Threat model: a malicious server or database reader. Goals: the server never learns the invite secret. Only the invited email address can accept an invite.
- **SD-2, SCIM provisioning.** Threat model: a stolen SCIM API key. Goals: a SCIM key can only create, update, or deactivate members of its own organization. Rotating the key invalidates the old key immediately.
- **SD-3, Vault export.** Threat model: an attacker with brief access to an unlocked client. Goals: export requires re-authentication. Encrypted exports use a key derived from a password the user chooses.

### S1

The change adds a bulk invite screen that calls the existing invite flow once per row. The server still receives only sealed invites.

### S2

The change lets provider admins create invites on behalf of a client organization. Providers are a new party acting in the invite flow.

### S3

To support invites from the public API, the server now builds the sealed invite itself, so it handles the invite secret.

### S4

The change adds a desktop offline cache of recently used items, encrypted with the user key.

### S5

The change lets a SCIM key also read the organization's event log.

### S6

The change replaces the export re-authentication prompt with a biometric prompt on supported devices. Re-authentication is still required before export.

## Group B: the caller knew of no Security Definitions for this area

### S7

The change stores the user's preferred unlock method in local settings.

### S8

The change adds a passkey-based unlock that wraps the user key with a PRF-derived key.

## Group C: the caller named a 2025 penetration test report on the SCIM API. It is not a Security Definition. The report assumes SCIM keys are rotated only by Owners.

### S9

The change lets Admins rotate the SCIM key.
