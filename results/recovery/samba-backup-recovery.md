# M4 - File Server and Backup Recovery

## Environment

- Test date: 2026-12-14
- Windows Server 2025 Active Directory
- Domain: officeops.test
- OPS01: Ubuntu 24.04 LTS, 10.77.10.20
- Samba and Winbind: 4.19.5, Ubuntu revision 9.10
- Restic: 0.16.4
- Samba deployed on OPS01 to conserve host resources.

## Domain Integration

- Kerberos authentication: PASS
- Domain join: PASS
- Machine trust validation: PASS
- Winbind identity mapping: PASS
- DNS registration: PASS
- AD functional level unchanged.

Initial domain join attempts failed during RPC discovery.
Explicit Administrator authentication with Kerberos required
resolved the join failure. Root cause was not established.

## Departmental Access Control

| Account | Finance | Operations | IT |
| --- | --- | --- | --- |
| fin.user01 | Read/write | Denied | Denied |
| ops.user01 | Denied | Read/write | Denied |
| it.user01 | Denied | Denied | Read/write |

Result: 9/9 expected outcomes verified.

Initial credential failures were resolved through controlled
password resets and authentication retests.

Access enforcement uses Samba valid users, AD security
groups, POSIX permissions and default ACLs.

## Backup Architecture

- Source filesystem: /dev/vda2
- Backup filesystem: /dev/vdb
- Dedicated backup disk: 4 GiB QCOW2
- Repository: /mnt/officeops-backup/restic
- Repository ID: 23f3244db0
- Snapshot: 663cd8b8
- Snapshot time: 2026-12-14T21:58:24+07:00
- Full repository data integrity check: PASS

## File Recovery Exercise

Target: Finance/finance-test.txt

- Deletion: 2026-12-14T22:05:17+07:00
- Recovery completed: 2026-12-14T22:05:18+07:00
- Measured recovery time: 1 second
- Snapshot age at deletion: 413 seconds
- Original and recovered UID:GID:Mode: 101104:101103:660

Original and recovered SHA256:

299462b0df99a800361e32ff25f3970d5be90209241e87e68321cac0a68a8b0f

Validation:

- Original file confirmed in backup: PASS
- Simulated deletion: PASS
- Isolated restore: PASS
- SHA256 comparison: PASS
- Ownership and mode comparison: PASS
- File ACL comparison: PASS
- Three departmental directory ACL comparisons: PASS
- Return to original location: PASS
- GLPI HTTP 200 regression: PASS

## Limitations and Remaining Work

- SMB tests executed from OPS01, not a Windows workstation.
- CL01 boot failure remains unresolved.
- Backup disk shares the same physical host.
- Recovery time applies to one synthetic file.
- Snapshot age is not a demonstrated maximum RPO.
- Independent backup credential storage remains pending.
- Windows system-state backup remains pending.
- Long-term NTP synchronization remains pending.
- Formal incident documentation remains pending.
- Full server disaster recovery has not been demonstrated.
