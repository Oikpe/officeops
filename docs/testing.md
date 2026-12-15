# Test results

The last infrastructure health check was on 15 December 2026. The detailed records and benchmark CSVs are under [results](../results/README.md).

| Area | Observed result | Remaining gap |
| --- | --- | --- |
| AD and DNS | Core services running; LDAP SRV resolves; 20 employees in 8/8/4 department groups | Full clean rebuild not repeated |
| Windows client | Earlier domain join, standard-user sign-in and GPO checks | CL01 currently offline; current client regression blocked |
| DHCP | Linux client acquired 10.77.10.101/24 in 6.489 s; DNS options and renewal verified | External leakage not independently tested |
| Delegation | Operations reset allowed; Finance and IT denied | Not an exhaustive privileged-account ACL audit |
| GLPI | 5 routing tests, 30 assertions; distinct requester/technician roles and queue isolation | Final export review incomplete |
| Incident handling | 8 records, including 2 escalation handoffs | 5 closed; 3 retrospective records remain solved |
| Samba | 3 allowed read/write tests, 6 expected denials; domain trust and service recovery verified | No independent Windows SMB client test |
| Backup | System State backup catalog verified; Restic file hash, ownership, mode and ACL matched | No full DC restore, host-loss recovery or post-snapshot missing-change measurement |
| Account automation | 9 trials, 1,860 accounts, 7,440 successful results, zero remaining test users; GUID consistency checked | Independent out-of-scope mutation audit and failure injection incomplete |
| Manual comparison | 21.469 s manual vs 0.837 s automated for three accounts | One small trial; operator-only time not isolated |
| Time | OPS01 synchronized to the internal DC time source | External UTC accuracy not established |
| Final regression | 11/11 core services running; AD trust, DHCP scope, GLPI and Restic snapshot healthy | Full end-to-end regression not repeated |

The benchmark measures sequential directory operations, not concurrent users. Both backup volumes share the physical host. The small file recovery interval was one second and the snapshot was 413 seconds old; this does not establish a production RTO or RPO.

The full original acceptance matrix and project planning records remain in the private working history. Publication security checks are separate from these technical results.
