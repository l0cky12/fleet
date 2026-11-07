# Microsoft Entra Administrative Unit Delegation Research Bank

Use this reference when diagnosing AU-scoped help-desk or password-reset failures. Verify current page text before relying on it; URLs are official Microsoft Learn sources checked 2026-07-31.

## Authoritative pages and the fact each supports

- [Administrative units](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/administrative-units): an AU scopes role permissions to its members. Adding a group to an AU scopes the group object, **not the group’s users**; users must be separate AU members for user-management operations.
- [Add users, groups, or devices to an AU](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-members-add): direct/assigned membership and the same group-versus-members distinction. Last updated 2026-03-04.
- [Dynamic AU membership](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-members-dynamic): dynamic membership rules and processing state. Last updated 2025-01-03.
- [Assign Microsoft Entra roles](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/manage-roles-portal): AU scope is `/administrativeUnits/<AU-ID>` and applies to AU members. It lists Helpdesk Administrator, Password Administrator, User Administrator, and Groups Administrator as AU-scope-capable roles. Helpdesk/Password Administrator reset passwords for non-administrators in the assigned AU; User Administrator has limited administrator-target capability.
- [Restricted management AUs](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-restricted-management): for objects in a restricted AU, direct Microsoft Entra modifications—including updating a user password—are blocked unless the administrator has an explicit assignment at that restricted-AU scope. Tenant-wide roles are not a shortcut; the page says even Global Administrators need an explicit restricted-AU-scoped assignment.
- [Graph administrativeUnit resource](https://learn.microsoft.com/en-us/graph/api/resources/administrativeunit?view=graph-rest-1.0): read `isMemberManagementRestricted`, `membershipType`, `membershipRule`, and `membershipRuleProcessingState`. `isMemberManagementRestricted` is the actual restricted-management property and is immutable; do not infer it from an AU display name.
- [List AU members](https://learn.microsoft.com/en-us/graph/api/administrativeunit-list-members?view=graph-rest-1.0): read-only proof of whether a specific user object is an AU member.
- [List role assignments](https://learn.microsoft.com/en-us/graph/api/rbacapplication-list-roleassignments?view=graph-rest-1.0): read-only evidence for principal, role definition, state, and directory scope.
- [Privileged roles and permissions](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/privileged-roles-permissions): password-reset target restrictions by role; AU-scoped assignments have additional restrictions. Exact privileged permission path: `microsoft.directory/users/password/update`.
- [Built-in role permissions reference](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference): exact permission path and built-in role descriptions.
- [Enable Password Writeback](https://learn.microsoft.com/en-us/entra/identity/authentication/tutorial-enable-sspr-writeback): in hybrid environments, writeback synchronizes Entra password changes to on-premises AD DS and requires separate connector/on-premises permissions.
- [SSPR deep dive](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-sspr-howitworks): writeback state affects synchronized/federated/pass-through users; authorization and downstream writeback are separate checks.

## Diagnostic decision sequence

1. Establish the exact failed operation, target classification, portal path, error code, timestamp, correlation ID, and whether the failure is one target/all targets or one help-desk member/all members.
2. Read the teacher AU by ID. Verify display name, `isMemberManagementRestricted`, membership type/rule/processing state, and member object types.
3. Prove target membership by listing AU members or using an equivalent read-only membership check. Never infer user scope from a teacher group being in the AU.
4. Read every role assignment. Confirm the exact principal object ID, principal type, built-in role definition, active/permanent state, and exact scope `/administrativeUnits/<teacher-AU-ID>`.
5. Confirm effective membership of the operator in the role-assigned help-desk group, including nested-membership behavior and whether the group is security-enabled/role-assignable as required.
6. Compare the working cadet AU using the same fields; treat it as a baseline, not proof that the teacher configuration should match.
7. Only after authorization checks pass, inspect target account role/protection state and sync/federation/writeback state.

## Least-privilege guidance

If evidence shows a missing or incorrectly scoped assignment, prefer the existing Helpdesk Administrator role on the existing help-desk group at the exact teacher AU scope, and only for non-administrator teacher targets. Do not recommend Global Administrator or tenant-wide User Administrator as a shortcut. If targets are administrators, stop and classify the required operation before proposing a stronger AU-scoped role; do not broaden access speculatively.

## Reusable evidence-gap language

“No live tenant/API evidence was supplied. The supplied role, membership, restricted-management, PIM, and cadet-working claims remain unverified. The result distinguishes Microsoft-documented behavior from tenant hypotheses and does not claim that remediation occurred.”

## Pitfalls

- AU display-name suffixes such as `[Restricted management]` are clues only; verify `isMemberManagementRestricted`.
- A group inside an AU is not equivalent to its users being inside the AU.
- A role shown in a portal view is not proof of the assignment’s directory scope; inspect role-assignment data.
- A working comparison AU does not prove identical membership, role scope, licensing, target classification, or sync state.
- Password authorization failure and password-writeback failure are different stages; do not add Entra roles to fix a downstream sync problem.
- Keep all proposed changes explicitly labeled as approval-required; read-only diagnosis must not include PATCH/POST/write commands.
