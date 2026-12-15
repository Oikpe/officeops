# INC-01 - Domain Password Reset

Date: 2026-12-13
GLPI ticket: 6
Type: Service request
Requester: ops.user01
Technician: helpdesk.l1
Assigned group: Service Desk - L1
Priority: Medium
Final status: Closed (6)

## Execution
- Request submitted through employee self-service portal.
- Automatic L1 routing verified.
- Technician follow-up recorded.
- Account enabled and within authorized Operations OU.
- Password reset using delegated L1 credentials.
- New password authenticated successfully against AD.
- Employee console login on CL01 verified.
- Logon server: DC01.
- Solution submitted and accepted by requester.

## Measured results
AD password reset: 0.1099747 seconds

GLPI database timestamps:
Opened:   2026-12-13 03:28:17
Solved:   2026-12-13 04:33:54
Closed:   2026-12-13 04:36:38
Deadline: 2026-12-14 03:28:17

Resolution: 3937 seconds
Ticket lifecycle: 4101 seconds
Resolution SLA: MET

## Unexpected workstation issue
CL01 stalled during employee sign-in.
RDP administrator connection also stalled.
Graceful shutdown request was unsuccessful.
VM reset restored workstation usability.
Root cause remains undetermined.

## Limitations
- Synthetic employee and authorized lab exercise.
- No production customer impact.
- Old password rejection not explicitly tested.
- Real-world identity verification not demonstrated.
- Response SLA measurement not independently verified.
- Reset execution time excludes investigation and recovery.
