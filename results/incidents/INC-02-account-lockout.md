# INC-02 — Account Lockout and Recovery

## Incident overview

- Date: 2026-12-13
- Environment: OfficeOps isolated enterprise lab
- GLPI ticket: #7
- Type: Incident
- Category: Account Lockout
- Priority: Medium (P3)
- Requester: ops.user01
- Affected account: ops.user02
- Initial technician: helpdesk.l1
- Escalated technician: infra.l2
- Recovery authority: OFFICEOPS\Administrator

## Baseline and fault reproduction

The affected account initially required a password
change at first logon. A lab password was prepared
and successful LDAPS authentication was verified.

The original domain lockout threshold was zero.

The initial fine-grained password policy creation
failed with AD error 8423. A revised temporary
policy was subsequently created and verified.

Temporary policy:
- Name: OfficeOps-INC02-Lockout-Test
- Scope: ops.user02 only
- Lockout threshold: 5 attempts
- Lockout duration: 120 minutes
- Observation window: 10 minutes

Five controlled unsuccessful LDAPS authentication
attempts reproduced the account lockout.

Attempts 1-4: LockedOut=False
Attempt 5: LockedOut=True, BadPwdCount=5

Observed reproduction time: approximately 181 ms.

## Incident handling

GLPI automatically assigned the incident to
Service Desk - L1 with the P3 service levels:

- Time to own: 2 hours
- Time to resolve: 24 hours

The L1 technician confirmed the locked account
and five failed authentication attempts.

A delegated Unlock-ADAccount operation failed:

Insufficient access rights to perform the operation

No additional AD privileges were granted.

## ESC-01 — L1 to L2 escalation

The L1 technician recorded an escalation note.
Cross-queue reassignment was unavailable through
the L1 interface during the exercise.

The GLPI administrator reassigned ticket #7 to:

- Group: Infrastructure - L2
- Technician: infra.l2

The L2 technician received the ticket and
confirmed the account remained locked.

AD group membership for infra.l2:
- Domain Users

The resultant password policy could not be
retrieved using L2 credentials. Administrator
access subsequently confirmed the policy existed.

L2 unlock permissions were not directly tested.

## Recovery and audit evidence

Windows Security Event 4740:
- Record ID: 17720
- Time: 2026-12-13 15:22:03 WIB
- Target: ops.user02
- Caller computer: DC01

Windows Security Event 4767:
- Record ID: 18269
- Time: 2026-12-13 15:55:50 WIB
- Target: ops.user02
- Actor: OFFICEOPS\Administrator

Observed lockout-to-unlock interval: 2027 seconds
(33 minutes and 47 seconds).

The administrator recovery script was submitted
multiple times. A subsequent invocation stopped
because the account was already unlocked.

The successful unlock is supported by Event 4767.
The exact successful invocation and operation
latency were not independently captured.

## Validation and rollback

Validation time:
2026-12-13T15:58:49.9736565+07:00

Results:
- LDAPS authentication: PASS
- Account enabled: True
- LockedOut: False
- BadPwdCount: 0
- PasswordExpired: False
- Temporary policy removal: PASS
- Remaining fine-grained policy: None
- Original domain lockout settings retained: PASS

Original domain lockout settings:
- Threshold: 0
- Duration: 10 minutes
- Observation window: 10 minutes

The account preparation password change was retained.
The temporary policy was removed.

## Service restoration and closure

Self-Service portal access was tested following
recovery.

Infrastructure L2 submitted the solution in GLPI.
The requester reviewed and approved the solution.

Ticket closure was confirmed by the operator.
Exact closure timestamp was not captured here.

## Lessons learned

- Password reset delegation does not necessarily
  include account unlock permissions.
- GLPI technician roles do not confer AD privileges.
- Escalation can preserve least-privilege boundaries
  without granting additional permissions.
- Security audit events provide independent
  evidence of account state changes.
- Recovery scripts should handle repeated
  execution and partial completion safely.
- Temporary test policies require explicit cleanup.

## Evidence limitations

This record summarizes observed terminal output,
GLPI screenshots and operator-reported actions.

Raw Security Event exports are not included.

All accounts, incidents and service levels belong
to a synthetic lab environment. No production
customer impact or real-world SLA is claimed.
