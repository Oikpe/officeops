# REQ-012 - Employee Offboarding

## Overview

- Date: 2026-12-14
- GLPI ticket: #10
- Requester: ops.user01
- Technician: helpdesk.l1
- Target employee: ops.user09
- GLPI user ID: 29
- Execution authority: OFFICEOPS Administrator

## Active Directory revocation

Started:
2026-12-14T19:55:45.4232551+07:00

Before:
- Enabled: True
- Groups: Domain Users, GG_Operations_Users

Actions:
- Disabled the AD account.
- Removed GG_Operations_Users membership.
- Retained the employee identity record.

After:
- Enabled: False
- Remaining group: Domain Users
- Original OU retained.

Execution time: 0.2997178 seconds.

Completed:
2026-12-14T19:55:46.7977817+07:00

## Authentication validation

The lab password was reset because the operator
could not recall the original password.

The AD account remained disabled.

A subsequent GLPI LDAP login attempt was rejected
with "Incorrect username or password".

Result: New authentication attempt denied.

The generic error does not independently establish
the precise LDAP rejection reason.

## Application access revocation

Operations group membership was removed in GLPI,
as confirmed by the operator.

The GLPI identity record was retained.

The final GLPI Active flag was not independently
verified after the requested deactivation.

## Request closure

The L1 technician submitted a formal solution.
Requester ops.user01 approved the solution.

GLPI displayed acceptance:
2026-12-14 13:16

The displayed timezone was not independently verified.

## Results and limitations

- AD account disabled: PASS
- AD department membership removed: PASS
- New authentication attempt denied: PASS
- GLPI group removal: Operator confirmed
- Identity retention: PASS
- Requester acceptance: PASS

Existing session revocation was not tested.
Final GLPI deactivation requires verification.
No production access or real employee is involved.
