# INC-007 - Departmental Shared Folder Access

- GLPI ticket: 12
- Status: Solved
- Exercise date: 2026-12-14
- Service: Samba on OPS01

## Diagnosis

Validated AD membership, Winbind identity mapping,
department security groups and filesystem ACLs.

## Verification

| Department | Finance | Operations | IT |
| --- | --- | --- | --- |
| Finance | Allowed | Denied | Denied |
| Operations | Denied | Allowed | Denied |
| IT | Denied | Denied | Allowed |

All nine access checks passed, including three authorized
read/write checks and six expected access denials.

Expected security restrictions were retained.

## Evidence

See results/recovery/samba-backup-recovery.md.

## Limitations

Synthetic identities and Linux SMB client.
No independent Windows client validation.
Retrospective ticket; no requester acceptance claimed.
