# REQ-011 - Employee Onboarding

## Request overview

- Date: 2026-12-14
- GLPI ticket: #9
- Requester: ops.user01
- Solution author: helpdesk.l1
- Provisioning authority: OFFICEOPS Administrator
- Environment: OfficeOps synthetic enterprise lab

## AD preflight

Reference employee: ops.user08
Department: Operations

Identity collision check: PASS

## Authorized provisioning

Provisioning started:
2026-12-14T18:03:21.4868581+07:00

Created employee:
- Username: ops.user09
- Display name: Operations User 09
- UPN: ops.user09@officeops.test
- Department: Operations
- OU: OU=Operations,OU=OfficeOps,DC=officeops,DC=test

The account was created disabled.
A password was configured through a secure prompt.
Expected memberships were validated before enabling.

AD group memberships:
- Domain Users
- GG_Operations_Users

Final account state:
- Enabled: True
- LockedOut: False
- PasswordExpired: False
- Unexpected group memberships: None observed

Measured provisioning execution: 0.4133026 seconds.

Final AD validation:
2026-12-14T18:03:22.0786715+07:00

The measurement excludes password entry,
ticket handling, LDAP import and portal testing.

## LDAP integration

Import started:
2026-12-14T18:15:41+07:00

Native GLPI LDAP CLI, create-new-only mode:
- Imported: 1
- Synchronized: 0
- Deleted: 0
- Restored: 0

The new user was verified in GLPI as active.
The existing 20-employee mapping script was not modified.

## Application authorization

The LDAP import supplied dynamic Self-Service
authorization in the OfficeOps entity.

A redundant static Self-Service authorization
was accidentally added during UI handling.
Removal was instructed, but the final authorization
row count was not independently reverified.

Static Operations group membership was added.
The group changed from eight to nine members.

No administrative or technician profile was
observed in the new employee's profile selector.

## Functional validation

- AD account creation: PASS
- Expected AD memberships: PASS
- LDAP import: PASS
- GLPI Operations membership: PASS
- Employee portal authentication: PASS
- Self-Service interface: PASS
- Ticket list: No results found

The employee screenshot identifies OPS.USER09
and shows only the Self-Service profile.

The empty ticket list supports limited visibility,
but is not an exhaustive authorization test.

## Request closure

The L1 technician submitted a formal solution.
Requester ops.user01 approved the solution.

GLPI displayed acceptance:
2026-12-14 12:37

The GLPI display timezone was not independently verified.

## Lessons and limitations

- Provision disabled accounts before enabling access.
- Validate membership against an explicit allowlist.
- Distinguish AD groups from application authorization.
- Inspect dynamic authorization before manual assignment.
- Preserve identity records for subsequent offboarding.

No real employee or HR approval is claimed.
Password change at first logon was disabled for this
controlled lab exercise.

CL01 workstation sign-in and Samba access were not tested.
No production readiness or exhaustive access-control
claim is made.

The account remains enabled for REQ-012 offboarding.

Evidence consists of observed terminal output,
screenshots and operator-reported actions.
