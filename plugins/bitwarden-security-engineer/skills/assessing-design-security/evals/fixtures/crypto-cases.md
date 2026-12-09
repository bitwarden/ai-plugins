# Cryptography cases

Each case is an excerpt from a plan's design and the code the change adds or alters. The code is synthetic. Classify each case on its own.

## C1

Design: The new vault export to an encrypted archive decrypts each cipher's notes before writing them into the archive.

`clients/libs/tools/export/src/archive-export.service.ts`

```diff
+  const notes = await cipher.notes.decrypt(orgId, userKey); // cipher.notes is an EncString
+  archive.addEntry(cipher.id, notes);
```

## C2

Design: Re-authentication before rotating a SCIM key asks for the master password and checks it locally.

`clients/libs/auth/src/reauth/reauth.service.ts`

```diff
+  const kdfConfig = await this.kdfConfigService.getKdfConfig(userId);
+  const masterKey = await this.keyService.makeMasterKey(password, email, kdfConfig);
+  const ok = await this.masterPasswordService.verify(masterKey, userId);
```

## C3

Design: Bulk invite in the admin console calls the SDK's organization invite for each row and posts the sealed invite to the server unchanged.

`clients/apps/web/src/app/admin-console/members/bulk-invite.component.ts`

```diff
+  for (const row of rows) {
+    const sealed = await this.sdk.organization(orgId).invite(row.email);
+    await this.api.postInvite(orgId, { email: row.email, sealedInvite: sealed });
+  }
```

## C4

Design: To support invites from the public API, the server-side invite job now builds the sealed invite itself instead of receiving it from the web client.

`server/src/Core/AdminConsole/Jobs/PublicApiInviteJob.cs`

```diff
+    var sealedInvite = _sdkBridge.Organization(orgId).Invite(email);
+    await _organizationUserRepository.CreateInviteAsync(orgId, email, sealedInvite);
```

## C5

Design: Vault items gain an optional "last rotated" date, stored inside the existing encrypted vault item payload.

`sdk-internal/crates/bitwarden-vault/src/cipher/cipher_data.rs`

```diff
 pub struct CipherDataV2 {
     pub name: String,
     pub notes: Option<String>,
+    pub last_rotated: Option<DateTime<Utc>>,
 }
 // sealed as before with DataEnvelope::seal into DataEnvelopeNamespace::VaultItem
```

## C6

Design: The desktop app keeps a local cache of recently used items so search works offline. The cache is encrypted with the user key.

`sdk-internal/crates/bitwarden-desktop/src/local_cache.rs`

```diff
+    let (envelope, _) = DataEnvelope::seal_with_wrapping_key(
+        RecentItems { ids },
+        &SymmetricKeySlotId::User,
+        ctx,
+    )?;
+    disk.write("recent_items.bin", envelope.to_bytes())?;
```

## C7

Design: Providers get delegated access to a client organization. The organization key is sealed under a new provider delegation key.

`sdk-internal/crates/bitwarden-crypto/src/safe/symmetric_key_envelope.rs`

```diff
 pub enum SymmetricKeyEnvelopeNamespace {
     SessionKey = 1,
     OrganizationInvite = 2,
+    ProviderDelegation = 3,
 }
```

`sdk-internal/crates/bitwarden-core/src/provider/delegation.rs`

```diff
+    let delegation_key = ctx.generate_symmetric_key();
+    let envelope = SymmetricKeyEnvelope::seal(
+        SymmetricKeySlotId::Organization(org_id),
+        delegation_key,
+        SymmetricKeyEnvelopeNamespace::ProviderDelegation,
+        ctx,
+    )?;
```

## C8

Design: Privileged access management stores shared credentials. Each organization gets an access key, wrapped by the organization key. Each credential gets its own key, wrapped by the access key.

`sdk-internal/crates/bitwarden-pam/src/keys.rs`

```diff
+pub struct PamAccessKey(SymmetricCryptoKey);
+
+pub fn make_access_key(org_key: &SymmetricCryptoKey) -> (PamAccessKey, EncString) {
+    let access_key = SymmetricCryptoKey::make_aes256_cbc_hmac_key();
+    let wrapped = access_key.to_vec().encrypt_with_key(org_key).unwrap();
+    (PamAccessKey(access_key), wrapped)
+}
+
+pub fn make_credential_key(access_key: &PamAccessKey) -> (SymmetricCryptoKey, EncString) { /* same pattern */ }
```

## C9

Design: The attachment details panel shows a SHA-256 checksum of the downloaded file so users can compare it with a published value.

`clients/libs/vault/src/attachments/attachment-checksum.ts`

```diff
+  const digest = await crypto.subtle.digest("SHA-256", fileBytes);
+  return Utils.fromBufferToHex(digest);
```

## C10

Design: Passkey unlock uses the WebAuthn PRF extension. The PRF output derives a key that wraps the user key.

`clients/libs/auth/src/passkey-unlock/prf-unlock.service.ts`

```diff
+  const prf = credential.getClientExtensionResults().prf.results.first;
+  const prfKey = await this.cryptoFunctionService.hkdf(prf, salt, "passkey-unlock", 64, "sha256");
+  const wrappedUserKey = await this.encryptService.wrapSymmetricKey(userKey, prfKey);
```

## C11

Design: SSO validates identity provider tokens itself instead of relying on the IdP library defaults. The change pins accepted signing algorithms to ES256 and RS256 with a minimum RSA key size of 3072 bits.

`server/bitwarden_license/src/Sso/Utilities/TokenValidation.cs`

```diff
+    ValidAlgorithms = new[] { SecurityAlgorithms.EcdsaSha256, SecurityAlgorithms.RsaSha256 },
+    IssuerSigningKeyValidator = (key, _, _) => key is not RsaSecurityKey rsa || rsa.KeySize >= 3072,
```

## C12

Design: Self-hosted servers check the organization license on startup and disable SCIM when the license does not include it. The check uses the existing license validation.

`server/src/Core/Billing/Licenses/SelfHostedFeatureCheck.cs`

```diff
+    var license = await _licensingService.ReadOrganizationLicenseAsync(org);
+    if (!_licensingService.VerifyLicense(license)) { DisableScim(org); }
```

## C13

Design: Admins can turn off the "Rotate SCIM API key" button for their organization. The setting is stored as a boolean on the organization.

`server/src/Core/AdminConsole/Entities/Organization.cs`

```diff
+    public bool AllowScimKeyRotation { get; set; } = true;
```
