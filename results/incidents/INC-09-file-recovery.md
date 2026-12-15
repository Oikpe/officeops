# INC-009 - Synthetic Finance File Deletion

- GLPI ticket: 13
- Status: Solved
- Exercise date: 2026-12-14
- Service: Samba and Restic on OPS01

## Recovery

Controlled deletion of Finance/finance-test.txt at 22:05:17 WIB.
Restored from Restic snapshot 663cd8b8 to an isolated target,
verified integrity and permissions, then returned to service.

## Verification

- Recovery completed: 22:05:18 WIB
- Observed recovery duration: 1 second
- Snapshot age: 413 seconds
- SHA256: matched
- Ownership and mode: matched
- File and directory ACLs: matched
- GLPI HTTP status: 200

## Evidence

See results/recovery/samba-backup-recovery.md.

## Limitations

Small synthetic file, not a production recovery benchmark.
Snapshot age is not a guaranteed RPO.
Post-snapshot changes and host failure were not tested.
Retrospective ticket; no requester acceptance claimed.
