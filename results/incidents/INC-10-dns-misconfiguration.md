# INC-10 — DNS Misconfiguration

## Incident overview

- Exercise dates: 2026-12-13 to 2026-12-14
- Environment: OfficeOps isolated enterprise lab
- GLPI ticket: #8
- Category: DNS Resolution (NET-01)
- Priority: Medium
- Requester: ops.user01
- Initial technician: helpdesk.l1
- Escalated technician: infra.l2
- Recovery authority: OFFICEOPS\Administrator
- DNS server: DC01 (10.77.10.10)
- Diagnostic client: OPS01 (10.77.10.20)

## Healthy baseline

A temporary synthetic DNS A record was created
to isolate the exercise from existing AD records.

Hostname: inc10-portal.officeops.test
Correct address: 10.77.10.20
TTL: 60 seconds

Server validation:
2026-12-13T16:49:18.6091287+07:00

Client validation:
2026-12-13T16:49:30+07:00

Observed DNS response:
inc10-portal.officeops.test. 60 IN A 10.77.10.20

Direct web service access: HTTP 200

## Controlled fault injection

The synthetic A record was changed using
Set-DnsServerResourceRecord.

Fault address: 192.0.2.123

Fault timestamp:
2026-12-13T16:53:15.7246846+07:00

Client observation:
2026-12-13T16:53:30+07:00

Observed DNS response:
inc10-portal.officeops.test. 60 IN A 192.0.2.123

DNS status: NOERROR
Authoritative answer: Yes
Direct web service access: HTTP 200

AD discovery remained operational:
_ldap._tcp.dc._msdcs.officeops.test.
600 IN SRV 0 100 389 dc01.officeops.test.

The fault was isolated to the synthetic record.
No connection to the incorrect address was attempted.

## Incident handling

Ticket #8 was created by ops.user01 and routed
to Service Desk - L1.

The lab was shut down overnight before the
incident handling workflow was completed.

Post-startup verification:
2026-12-14T12:33:34+07:00

- Incorrect DNS address persisted: 192.0.2.123
- Direct web service: HTTP 200
- AD LDAP SRV resolution: successful

L1 acknowledged the incident publicly and
recorded private diagnostic findings.

Root cause: incorrect DNS A record, rather
than failure of the underlying web service.

The diagnostic findings were obtained from
OPS01 and reviewed by the technician.

## ESC-02 — L1 to L2 escalation

L1 documented the need for authorized
server-side DNS correction.

The GLPI administrator performed the
cross-queue reassignment.

New assignment:
- Infrastructure - L2
- infra.l2

L2 accepted the escalation through a private
follow-up and requested authorized correction.

The handoff and L2 acceptance were confirmed
through the GLPI ticket screenshot.

No additional privileges were granted to
either technician. DNS write permissions
were not independently tested for these roles.

## Authorized recovery

Recovery account:
OFFICEOPS\Administrator

Recovery started:
2026-12-14T12:53:42.3245483+07:00

The administrator restored the synthetic
A record to 10.77.10.20.

Server validation completed:
2026-12-14T12:53:42.9987655+07:00

Observed correction and server validation
interval: 0.674 seconds.

## Client-side validation

Timestamp:
2026-12-14T12:54:45+07:00

Observed DNS response:
inc10-portal.officeops.test. 60 IN A 10.77.10.20

Results:
- Correct DNS resolution: PASS
- Hostname HTTP access: HTTP 200
- Direct IP HTTP access: HTTP 200
- AD LDAP SRV resolution: PASS

The observed fault-to-client-validation
interval was approximately 20 hours,
1 minute and 29 seconds.

This includes the overnight lab shutdown.
It is not active troubleshooting time or
a production MTTR measurement.

## Solution and requester acceptance

L2 initially recorded the recovery summary
as a public follow-up instead of a Solution.

The workflow was corrected by submitting
a formal GLPI Solution.

Requester ops.user01 approved the solution.
The screenshot shows Solution Approved
and acceptance on 2026-12-14 at 06:04
in the GLPI displayed clock.

The displayed GLPI time zone was not
independently verified.

Ticket type was previously observed as Request.
Correction to Incident was instructed but
was not independently verified.

## Cleanup and regression validation

Cleanup started:
2026-12-14T13:13:10.6382827+07:00

Cleanup completed:
2026-12-14T13:13:10.7047726+07:00

PASS: Temporary DNS record removed

Final client validation:
2026-12-14T13:15:04+07:00

- Synthetic hostname: NXDOMAIN (expected)
- AD LDAP SRV: successful
- DC01 A record: 10.77.10.10
- Original web service: HTTP 200

The temporary record was removed after
successful recovery and requester acceptance.

## Lessons learned

- Compare hostname resolution with direct IP access.
- A DNS NOERROR response can contain incorrect data.
- Separate application availability from DNS faults.
- Preserve least-privilege escalation boundaries.
- Validate dependent AD services after DNS changes.
- Distinguish follow-ups from formal GLPI solutions.
- Remove synthetic DNS records after testing.

## Result and limitations

Technical recovery: PASS
Escalation handoff: PASS
Requester solution acceptance: PASS
Temporary record cleanup: PASS
Final regression checks: PASS

This record summarizes observed terminal
outputs, screenshots and operator actions.
It is not a raw terminal transcript.

Operator effort was not independently measured.
No production outage or SLA compliance is claimed.

CL01 was not used because its boot stability
issue remains unresolved.
