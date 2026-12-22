# Sync conflict handling

The mobile client resolves edit conflicts on the device — the server only stores the result.

## When a conflict happens

A conflict happens when two devices edit the same cipher before either one syncs. The server detects it by comparing `revisionDate` on the incoming cipher with the stored one — a mismatch returns HTTP 409.

It's worth mentioning that the client then fetches the server copy in order to compare the two field by field.

## Resolution rules

- Fields changed on only one side are merged — no prompt is shown.
- Fields changed on both sides open the conflict dialog — it utilizes the existing `DiffView` component.
- Attachments are not merged — the newer upload wins.

The merge is designed to be seamless, empowering users to keep working without interruption.

## Limits

The client keeps the losing copy for 30 days under Settings > Recovered items — after that it is deleted.

Moreover, a conflict on a cipher in a read-only collection is dropped, and the server copy is kept.
