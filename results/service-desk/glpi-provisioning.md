# GLPI automated provisioning

Date: 2026-12-11
Environment: OPS01 / OfficeOps lab
Application: GLPI 11.0.14
API: Legacy REST API v1
Access: Localhost through SSH administration

## Provisioning results

| Object | Count |
|--------|------:|
| Groups | 5 |
| ITIL categories | 10 |
| Computer assets | 2 |
| SLM | 1 |
| SLA definitions | 8 |
| Ticket business rules | 6 |
| Total | 32 |

## Business rule validation

| Rule | ID | State |
|------|---:|-------|
| Route to L1 | 92 | Active |
| Route to L2 | 93 | Active |
| SLA P1 Critical | 94 | Active |
| SLA P2 High | 95 | Active |
| SLA P3 Medium | 96 | Active |
| SLA P4 Low | 97 | Active |

All six rules passed configuration readback checks.

## Security

- Default application passwords changed.
- Unused default accounts disabled.
- Legacy API restricted to localhost.
- Application accessed through SSH tunnel.
- Credentials supplied interactively.

## Limitations

- Functional routing and SLA tests remain pending.
- Category and asset existence confirmed through UI.
- Hardware inventory is not yet automated.
- LDAP authentication and profile mapping pending.
- Full network isolation and patch validation pending.
- Default API credential login remains temporarily enabled.

This document summarizes observed lab results.
It is not a raw execution transcript.
