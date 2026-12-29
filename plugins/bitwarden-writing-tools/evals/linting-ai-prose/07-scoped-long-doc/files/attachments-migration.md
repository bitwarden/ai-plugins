# Attachment storage migration runbook

This runbook covers moving cipher attachments from the `att-legacy` storage account to `att-2026`. It is a robust, seamless process — most of it runs unattended.

Owner: Platform Storage team. Change ticket: OPS-7731.

## Scope

The migration moves every blob under `attachments/` and nothing else. Send files, org logos, and export archives stay where they are.

- In scope: 41 million blobs, about 3.8 TB.
- Out of scope: the `sends/` and `exports/` prefixes.
- Not changed: attachment encryption. Blobs are copied as stored and are not decrypted at any point.

## Prerequisites

It's important to note that the following items must be in place before the copy phase starts.

1. The `att-2026` account exists in the same region as `att-legacy`.
2. The migration identity has `Storage Blob Data Contributor` on both accounts.
3. The API is on version 2026.11.2 or later, which adds the `attachments.read_source` flag.
4. The on-call engineer has the break-glass role for the week of the cutover.

Check the identity's access with:

```bash
az role assignment list --assignee "$MIGRATION_ID" --scope "$ATT_2026_SCOPE" -o table
```

## Schedule

| Phase   | Starts (UTC)     | Expected length | Customer impact    |
| ------- | ---------------- | --------------- | ------------------ |
| Copy    | 2026-12-07 02:00 | 5 days          | None               |
| Verify  | 2026-12-12 02:00 | 8 hours         | None               |
| Cutover | 2026-12-13 03:00 | 20 minutes      | Uploads return 503 |
| Cleanup | 2026-12-27 03:00 | 2 hours         | None               |

Uploads are rejected during cutover. Downloads keep working throughout.

## Copy phase

The copy job reads the blob inventory and copies each blob server-side. It is restartable: a blob whose destination already has the same MD5 is skipped.

Start the job:

```bash
storage-migrate copy --source att-legacy --dest att-2026 --prefix attachments/ --workers 64
```

The job writes a checkpoint every 10,000 blobs to `migrate-state/checkpoint.json`. If the job stops, start it again with the same command. It resumes from the checkpoint.

Throttling shows up as HTTP 503 from the storage account. The job backs off for 30 seconds and retries. If more than 2% of requests are throttled over 15 minutes, lower `--workers` to 32.

New uploads during the copy phase still land in `att-legacy`. The job picks them up on its final pass, which runs after the inventory is exhausted.

## Verify phase

Verification compares the two accounts blob by blob.

```bash
storage-migrate verify --source att-legacy --dest att-2026 --prefix attachments/ --report verify-report.csv
```

The report has one row per mismatch. A clean run produces a header row and nothing else. Do not start the cutover with any mismatch outstanding.

Common mismatches:

- **Missing in destination:** the blob was uploaded after the final pass. Run `storage-migrate copy` again.
- **MD5 differs:** the source blob changed during the copy. Run `storage-migrate copy --overwrite` for that blob.
- **Extra in destination:** the source blob was deleted during the copy. Delete the destination blob by hand.

## Cutover

The cutover is fast, safe, and simple.

1. Announce the window in #ops-changes 30 minutes before the start.
2. Set `attachments.uploads_enabled` to `false`. Uploads now return 503.
3. Run the copy job one last time and wait for it to exit with code 0.
4. Run the verify job. The report must be clean.
5. Set `attachments.read_source` to `att-2026`.
6. Set `attachments.write_target` to `att-2026`.
7. Set `attachments.uploads_enabled` to `true`.
8. Upload and download a test attachment from a staff account.

If step 4 reports a mismatch, fix it and repeat steps 3 and 4. Do not continue to step 5 with a mismatch.

## Rollback

This section takes a closer look at how to undo the cutover.

Roll back if the download error rate stays above 1% for 10 minutes after cutover, or if the test attachment in step 8 fails.

In order to roll back, utilize the same flags the cutover set:

1. Set `attachments.uploads_enabled` to `false`.
2. Set `attachments.read_source` to `att-legacy`.
3. Set `attachments.write_target` to `att-legacy`.
4. Copy back the blobs written since cutover:

   ```bash
   storage-migrate copy --source att-2026 --dest att-legacy --prefix attachments/ --since "$CUTOVER_TIME"
   ```

5. Set `attachments.uploads_enabled` to `true`.

The copy in step 4 MUST finish before step 5 — otherwise attachments uploaded after cutover return 404 until someone copies them by hand.

The cleanup job leaves `att-legacy` untouched for 14 days, ensuring a smooth experience for operators.

Furthermore, it should be noted that rollback is safe to repeat. Each step sets a value and does not toggle it.

Rollback is not available after the cleanup phase deletes `att-legacy`. From then on, restore from the nightly backup instead, which takes about 9 hours.

Overall, this gives the team a dependable path back going forward.

## Monitoring

Watch the "Attachments" dashboard during every phase, providing valuable visibility into the migration.

| Signal              | Normal      | Act when                  |
| ------------------- | ----------- | ------------------------- |
| Copy rate           | 90 to 110/s | Below 50/s for 15 minutes |
| Throttled requests  | Under 0.5%  | Above 2% for 15 minutes   |
| Download error rate | Under 0.1%  | Above 1% for 10 minutes   |
| Checkpoint age      | Under 5 min | Above 20 minutes          |

Alerts page the storage on-call. The copy-rate alert is muted during the verify phase, because the copy job is idle then.

## Known issues

- Blobs larger than 256 MB copy in blocks, and the job reports them as one blob only after the last block commits. The copy rate dips while a large blob is in flight.
- The verify job loads the full inventory into memory. Run it on a host with at least 16 GB.
- A blob name with a trailing space fails to copy. There are 12 of these. Each is listed in OPS-7731 and gets copied by hand.

## Cleanup

Two weeks after cutover, the cleanup job deletes the `attachments/` prefix from `att-legacy`.

```bash
storage-migrate cleanup --source att-legacy --prefix attachments/ --confirm
```

The job refuses to run if `attachments.read_source` still points at `att-legacy`.

## Contacts

- Storage on-call: page `storage-primary`.
- Migration lead: ask in #platform-storage.

Let me know if anything here is unclear. Happy to help!
