# M4.4 - Windows System-State Backup

- Date: 2026-12-15
- Server: DC01
- OS: Windows Server 2025
- Method: Windows Server Backup (wbadmin)
- Backup target: B: (DC01_BACKUP)
- Filesystem: NTFS
- Dedicated virtual disk: 64 GiB
- Host storage: C:/Projects-Net-Backup/OfficeOps
- Version identifier: 12/15/2026-01:25
- Catalog backup time: 08:25 AM local
- Snapshot ID: 29ad4770-8816-4113-8cd2-3f56efc95bb1

## Validation

- Backup operation: SUCCESS
- System State backup: SUCCESS
- Backup catalog verification: PASS
- Recoverable items: Volumes, Files, Applications, System State
- Backup volume health: Healthy
- Remaining capacity: 50.39 GB of 63.98 GB

## Limitations

- No destructive recovery performed on the sole DC.
- Backup and source reside on the same physical host.
- Backup contains sensitive directory data.
- Backup completion and catalog timestamps use different
  display conventions; exact elapsed time was not measured.
- Full domain recovery has not been demonstrated.
