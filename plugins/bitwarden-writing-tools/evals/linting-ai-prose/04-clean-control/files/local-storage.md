# Local vault storage

The desktop client keeps an encrypted copy of the vault in a SQLite database in the user's application data folder. Each cipher stays encrypted with the user's account key. The client decrypts a cipher in memory only when the user opens it.

## Where the database lives

| Platform | Path                                          |
| -------- | --------------------------------------------- |
| Windows  | `%APPDATA%\Vault\data.db`                     |
| macOS    | `~/Library/Application Support/Vault/data.db` |
| Linux    | `~/.config/Vault/data.db`                     |

## Sync

The client asks the server for changes on two triggers:

- **Timer:** every 30 minutes.
- **Push:** whenever a push notification arrives.

If the server's revision date is newer than the local one, the client downloads the changed ciphers and replaces the local copies. If the client is offline, it retries at the next interval.

One question is still open ❓: whether the client should sync on metered networks.

## Resetting the database

To reset the local database:

1. Sign out of the desktop client.
2. Sign back in.

The client deletes the database file on sign-out and downloads the whole vault at the next sign-in. Large vaults take longer, because the client fetches every cipher before it shows the vault.

## Reporting a problem

If deleted items still appear after a reset, open Help > Troubleshooting, export the client log, and attach it to the support ticket. The log contains no vault data.
