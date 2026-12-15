# OfficeOps

A small office network running on Windows Server 2025 and Ubuntu. I built it to work with AD, DNS, DHCP and Linux file services together, rather than as separate labs.

## Network layout

```text
               Windows 11 / WSL2 / QEMU-KVM
                            |
                br-officeops (10.77.10.1)
                     10.77.10.0/24
                            |
            +---------------+---------------+
            |               |               :
           DC01            OPS01           CL01
       10.77.10.10     10.77.10.20     10.77.10.100
       AD / DNS / DHCP Samba / GLPI     Windows 11
            |               |           (offline)
      System State        Restic
      backup disk       backup disk
```

| VM | OS | vCPU / RAM |
| --- | --- | --- |
| DC01 | Windows Server 2025 | 2 / 4 GiB |
| OPS01 | Ubuntu 24.04 LTS | 2 / 3 GiB |
| CL01 | Windows 11 Enterprise | 2 / 4 GiB |

The domain is `officeops.test`. Each VM connects to the dedicated Linux bridge through a TAP interface. DC01 handles DNS and DHCP, while OPS01 uses the domain for Samba and GLPI authentication. I combined the Linux services on one VM to save memory.

## What works

- AD with 20 employee accounts across Finance, Operations and IT
- DNS, DHCP, workstation GPO and delegated password resets
- Samba with department-specific share permissions and filesystem ACLs
- GLPI with LDAPS, separate L1/L2 queues and scripted provisioning
- Windows System State backup and Restic file recovery
- CSV-based AD onboarding, offboarding and idempotent reruns

## Troubleshooting and recovery

| Test | Result |
| --- | --- |
| [DHCP connectivity](results/incidents/INC-05-dhcp-failure.md) | Lease in 6.489 s after reconnecting the client; renewal verified |
| [DNS misconfiguration](results/incidents/INC-10-dns-misconfiguration.md) | Corrected DNS record and restored HTTP access |
| [Delegated password reset](results/incidents/INC-01-password-reset.md) | Operations allowed, Finance and IT denied |
| [Samba permissions](results/recovery/samba-backup-recovery.md) | 3 allowed read/write checks, 6 expected denials |
| [File recovery](results/incidents/INC-09-file-recovery.md) | SHA-256, ownership, mode and ACL matched |

Samba took a few attempts to join the domain. The working configuration used Kerberos against DC01, although I could not isolate the cause of the earlier RPC failure. The [recovery notes](results/recovery/) cover that setup, backup testing and service recovery.

## AD automation

The [PowerShell script](tools/ad/Invoke-OfficeOpsLifecycle.ps1) validates CSV input, checks identity conflicts and limits account changes to a dedicated test OU. A second onboarding run leaves existing valid accounts unchanged.

Median elapsed time in seconds, three trials at each size:

| Accounts | Onboard | Rerun | Offboard | Cleanup |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 3.927 | 1.707 | 2.623 | 2.048 |
| 100 | 19.540 | 8.545 | 17.316 | 9.717 |
| 500 | 101.128 | 40.950 | 62.350 | 49.131 |

Across nine trials: 1,860 accounts provisioned, 7,440 successful lifecycle results, no recorded failures or duplicate result rows. A separate three-account run took 21.469 s manually and 0.837 s using automation, including manual operator interaction in the first measurement.

[Benchmark notes](results/automation/README.md) · [Summary CSV](results/automation/results/benchmark-summary.csv) · [Raw results](results/automation/results/)

## Documentation

| | |
| --- | --- |
| [Setup](docs/setup.md) | Network, directory and service configuration |
| [Operations](docs/operations.md) | Health checks, recovery and routine administration |
| [Testing](docs/testing.md) | Observed results and remaining gaps |
| [Results](results/README.md) | Test records, incidents and benchmark data |
| [Tools](tools/) | PowerShell and Python scripts |

Last tested: 15 December 2026. DC01 and OPS01 passed their final infrastructure health checks. CL01 is offline because of an unresolved boot issue. Its earlier domain join and GPO tests are historical. The lab uses synthetic data, and both backup disks share the same physical host.
