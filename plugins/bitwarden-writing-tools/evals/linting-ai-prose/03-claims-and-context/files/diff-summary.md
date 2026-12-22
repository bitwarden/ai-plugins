# Diff summary (PM-5310)

- Added `CollectionAccessQuery` in `src/Core/AdminConsole/Queries/CollectionAccessQuery.cs`.
- `CollectionService.GetManageableCollections` now calls `CollectionAccessQuery`. The old private helper is deleted.
- `CollectionAccessQuery` skips collections where the user's access is `ReadOnly`. The old helper returned them.
- Added `CollectionAccessQueryTests` (9 test cases).
- No database schema or API contract changes.
- No benchmarks were run.
