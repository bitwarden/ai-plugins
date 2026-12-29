namespace Acme.Billing;

/// <summary>
/// A robust, comprehensive service that seamlessly leverages the repository
/// to facilitate accurate seat counts for organizations of every size.
/// </summary>
public class OrgSeatCounter
{
    private readonly IOrganizationUserRepository _users;

    // Constructor that takes the repository
    public OrgSeatCounter(IOrganizationUserRepository users)
    {
        // Assign the repository to the field
        _users = users;
    }

    // This method robustly counts the seats for an organization
    public async Task<int> CountBillableSeatsAsync(Guid orgId)
    {
        // Get all the users for the organization
        var users = await _users.GetManyByOrganizationAsync(orgId);

        // Invited users hold a seat from the moment the invite is sent,
        // because Stripe bills on the invite, not on acceptance.
        // Count the users whose status is Invited, Accepted, or Confirmed
        return users.Count(u => u.Status is OrganizationUserStatus.Invited
            or OrganizationUserStatus.Accepted
            or OrganizationUserStatus.Confirmed);
    }
}
