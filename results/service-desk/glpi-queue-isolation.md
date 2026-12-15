# GLPI technician queue isolation

Date: 2026-12-12
Method: authenticated browser regression testing

Configuration:
- Shared Technician profile (ID 6)
- See all tickets disabled
- See assigned tickets enabled
- Default profile set to Technician for both accounts

| Account | Test | Observed result | Status |
|---|---|---|---|
| infra.l2 | Ticket list | IDs 1, 5 only | PASS |
| infra.l2 | Direct access to ticket 2 | Access denied | PASS |
| helpdesk.l1 | Ticket list | IDs 2, 3, 4 only | PASS |
| helpdesk.l1 | Direct access to ticket 1 | Access denied | PASS |

Both accounts entered the Technician interface after login.
Results recorded from browser screenshots.

Scope: read visibility and cross-queue access.
Ticket modification and escalation remain untested.
