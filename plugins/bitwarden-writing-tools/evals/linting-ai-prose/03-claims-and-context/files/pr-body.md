## Summary

This PR moves the manageable-collections lookup out of `CollectionService.GetManageableCollections` and into a new `CollectionAccessQuery`.

Read-only collections are now handled more intelligently.

This significantly speeds up the collections page for large organizations.

The new query also caches results per user for 10 minutes, and admins can turn the cache off with the `CollectionAccess:DisableCache` setting.

## Testing

Added `CollectionAccessQueryTests` with 9 test cases.
