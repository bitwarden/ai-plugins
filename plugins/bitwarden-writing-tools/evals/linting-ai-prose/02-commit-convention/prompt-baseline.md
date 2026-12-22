Clean up the AI-sounding prose in commit-msg.txt before I commit. Here's the diff:

```diff
--- a/src/Core/Services/InviteService.cs
+++ b/src/Core/Services/InviteService.cs
@@ -41,6 +41,10 @@ public async Task<Result> AcceptAsync(Guid inviteId, Guid userId)
     var invite = await _repo.GetAsync(inviteId);
+    if (invite.ExpiresAt <= _time.GetUtcNow())
+    {
+        return Result.Fail(InviteError.Expired);
+    }
     var user = await _users.GetAsync(userId);
--- a/test/Core.Test/Services/InviteServiceTests.cs
+++ b/test/Core.Test/Services/InviteServiceTests.cs
@@ -88,0 +89,12 @@
+    [Fact]
+    public async Task AcceptAsync_ExpiredInvite_ReturnsExpired()
```

Context: we added ExpiresAt last sprint but nothing enforced it, so forwarded invite emails stayed valid forever.
