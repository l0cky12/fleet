# Microsoft Graph PowerShell Entra diagnostics — expanded evidence bank

Use this reference for read-only Entra Administrative Unit, role/PIM, group, directory-role, and password-reset audit research. Verify exact cmdlet syntax with `Get-Command <cmdlet> -Syntax` against the installed SDK before deployment.

## Evidence map

### Group and operator

- `Get-MgGroup -GroupId $GroupId -Property id,displayName,securityEnabled,isAssignableToRole,visibility`
- `Get-MgGroupMember -GroupId $GroupId -All`
- `Get-MgGroupTransitiveMember -GroupId $GroupId -All`
- `Get-MgGroupOwner -GroupId $GroupId -All`
- REST: `GET /groups/{id}`, `/members`, `/transitiveMembers`, `/owners`
- Key group property: `isAssignableToRole`; do not infer role-assignable status from the name.
- Resolve and compare object IDs. Direct membership, transitive membership, ownership, and AU membership are different facts.
- Hidden memberships require `Member.Read.Hidden` in addition to normal member permissions.

### Administrative Unit

- `Get-MgDirectoryAdministrativeUnit -AdministrativeUnitId $AuId -Property id,displayName,membershipType,membershipRule,membershipRuleProcessingState,isMemberManagementRestricted,visibility`
- `Get-MgDirectoryAdministrativeUnitMember -AdministrativeUnitId $AuId -All`
- REST: `GET /directory/administrativeUnits/{id}` and `/members`
- Key properties: `membershipType` (`assigned`/`dynamic`), `membershipRule`, `membershipRuleProcessingState` (`On`/`Paused`), `isMemberManagementRestricted`, and `visibility` (`HiddenMembership`).
- `isMemberManagementRestricted` is authoritative; a display-name suffix is only a clue.
- A group in an AU does not prove its users are AU members. Prove the target user by object ID in the AU member collection.

### AU-scoped roles and PIM

- Permanent/direct assignments: `Get-MgRoleManagementDirectoryRoleAssignment -All`; REST `/roleManagement/directory/roleAssignments`; require exact `directoryScopeId` `/administrativeUnits/{AU-ID}`.
- Role definitions: `Get-MgRoleManagementDirectoryRoleDefinition -All`; inspect `id`, `displayName`, `templateId`, and `rolePermissions[].allowedResourceActions`.
- Active/PIM instances: `Get-MgRoleManagementDirectoryRoleAssignmentScheduleInstance -All`; REST `/roleManagement/directory/roleAssignmentScheduleInstances`.
- Eligible/PIM instances: `Get-MgRoleManagementDirectoryRoleEligibilityScheduleInstance -All`; REST `/roleManagement/directory/roleEligibilityScheduleInstances`.
- Schedule metadata: `Get-MgRoleManagementDirectoryRoleAssignmentSchedule -All` and `Get-MgRoleManagementDirectoryRoleEligibilitySchedule -All`.
- Active properties: `principalId`, `roleDefinitionId`, `directoryScopeId`, `startDateTime`, `endDateTime`, `assignmentType` (`Assigned`/`Activated`), `memberType` (`Direct`/`Inherited`/`Group`), and `activatedUsing`.
- Schedule properties: `status`, `scheduleInfo.startDateTime`, `scheduleInfo.expiration.type`, and `scheduleInfo.expiration.endDateTime`.
- Classify expired/inactive from status and UTC time bounds; Graph does not provide one universal `Inactive` value. Do not treat a missing active instance as proof of no historical assignment.

### Target user and directory roles

- `Get-MgUser -UserId $UserId -Property id,userPrincipalName,userType,accountEnabled,onPremisesSyncEnabled,onPremisesImmutableId`
- `Get-MgUserMemberOf -UserId $UserId -All`
- `Get-MgUserMemberOfAsDirectoryRole -UserId $UserId -All`
- Activated directory roles: `Get-MgDirectoryRole -All`, then `Get-MgDirectoryRoleMember -DirectoryRoleId $RoleId -All`.
- REST: `/users/{id}/memberOf`, `/users/{id}/memberOf/microsoft.graph.directoryRole`, `/directoryRoles`, `/directoryRoles/{id}/members`.
- `/directoryRoles` is activated role instances, not the complete role-definition or historical-assignment inventory.

### Password-reset audit

- `Get-MgAuditLogDirectoryAudit -Filter $Filter -All`
- REST: `GET /auditLogs/directoryAudits`
- Search the relevant activity names rather than assuming one pathway: `Reset password`, `Change user password`, `Admin started password reset`, `User started password reset`, and `User started password change`.
- Preserve `activityDateTime`, `activityDisplayName`, `category`, `correlationId`, `loggedByService`, `result`, `resultReason`, `initiatedBy`, `targetResources`, and `additionalDetails`.
- `result` can be `success`, `failure`, `timeout`, or `unknownFutureValue`; `resultReason` is the documented failure/timeout reason.

## Read-only permissions

Typical endpoint-specific permissions:

- AU: `AdministrativeUnit.Read.All`
- Group members/owners: `GroupMember.Read.All`
- Hidden memberships: `Member.Read.Hidden` when needed
- Role assignments/definitions: `RoleManagement.Read.Directory`
- Active schedule instances: `RoleAssignmentSchedule.Read.Directory`
- Eligible schedule instances: `RoleEligibilitySchedule.Read.Directory`
- Other-user profile: `User.Read.All`
- Directory-wide other-user `memberOf`: `Directory.Read.All` where required
- Directory audit: `AuditLog.Read.All`

Delegated access also requires a supported signed-in Entra role/custom role. OAuth consent alone does not grant authorization to manage or read restricted-AU member objects. Keep permission failures as `UNKNOWN`, never as a negative finding.

## Pagination and query behavior

Always use `-All` or follow every `@odata.nextLink`. Group members/transitive members document a default/max page size of 100/999. Role and audit collections support OData paging; audit supports `$skiptoken`. Advanced directory queries commonly require `ConsistencyLevel: eventual` and `$count=true`, and may be eventually consistent. Directory-role member listing has a documented 1,000-object default and does not support `$top` for page-size control.

## Safety and evidence language

Use only `Get-*` cmdlets and HTTP GET. Do not include write cmdlets or write requests. Separate Microsoft documentation facts from live-tenant results. Graph audit logs cannot by themselves prove downstream AD DS password-writeback or connector health. Remediation, if discussed, must be approval-required and not embedded in a read-only diagnostic.
