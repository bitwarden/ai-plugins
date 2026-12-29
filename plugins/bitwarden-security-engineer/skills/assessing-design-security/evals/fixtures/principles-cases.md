# Principles cases

Each case is a protected asset the assessment found while tracing a plan's change, with what the design does to it. The designs are synthetic. Decide each case on its own.

## P1

Asset: vault item names. Design: the server builds a search index from item names so search works on the web vault before unlock. Clients upload decrypted names to build the index.

## P2

Asset: the user key for members of an organization that uses Key Connector. Design: the organization's self-hosted Key Connector stores and returns the user key after SSO login, as it does today. The change adds a health check to Key Connector.

## P3

Asset: vault items. Design: the server can insert a "security notice" item into each user's vault. Clients display it like any other item, with no marker that the server wrote it.

## P4

Asset: decrypted autofill suggestions. Design: the browser extension caches decrypted suggestions in session storage to speed up autofill. The cache is cleared when the browser closes, but not when the vault locks.

## P5

Asset: decrypted autofill suggestions. Design: the same cache as P4, but the extension clears it on vault lock and on logout.

## P6

Asset: client organizations' vault items. Design: provider admins can open any client organization's vault from the provider portal. Today, they can open only the client organizations they are explicitly assigned to.

## P7

Asset: the organization's `UsePam` entitlement. Design: the billing sync writes `UsePam` from the subscription, and the server reads it to decide whether the PAM pages are available.

## P8

Asset: the self-hosted organization license file. Design: self-hosted servers read the license on startup and verify its signature before enabling licensed features.
