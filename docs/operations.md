# Operations

## Start and stop

Start DC01 before OPS01 so domain DNS and authentication are available. Start CL01 only if its boot issue is resolved and host memory allows it. Shut down the workstation first, OPS01 next and DC01 last. Verify the QEMU processes have exited before stopping WSL; leave unrelated labs alone.

## Health checks

On DC01, in elevated PowerShell:

```powershell
Get-Service NTDS,DNS,DHCPServer,KDC,Netlogon,W32Time
Get-ADDomainController -Identity DC01
Resolve-DnsName _ldap._tcp.dc._msdcs.officeops.test -Type SRV -Server 10.77.10.10
Get-DhcpServerv4Scope
Get-DhcpServerv4Binding
Get-DhcpServerv4OptionValue -ScopeId 10.77.10.0
```

On OPS01:

```bash
systemctl is-active apache2 mariadb smbd winbind systemd-timesyncd
sudo net ads testjoin
sudo wbinfo -t
curl -s -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1/
timedatectl show -p NTPSynchronized
findmnt /mnt/officeops-backup
```

If domain membership fails, check DNS, time, Kerberos and the account trust before changing permissions. For SMB access failures, check group membership, Winbind mapping, share rules and ACLs in that order. Avoid broad permission changes that would mask the cause.

## Backups and recovery

For DC01, confirm B: is the intended backup disk before starting Windows Server Backup:

```powershell
wbadmin start systemstatebackup -backupTarget:B: -quiet
wbadmin get versions -backupTarget:B:
```

Only the backup and catalog were tested. No destructive System State restore of the sole DC was performed.

For OPS01, verify the backup volume is mounted before writing to it:

```bash
findmnt /mnt/officeops-backup
sudo restic -r /mnt/officeops-backup/restic \
    --password-file /root/.officeops-restic-password snapshots
```

The source is `/srv/officeops/shares`. Restore a test file to an isolated directory first, compare SHA-256, numeric ownership, mode and ACL, then return the verified file to service. Record the recovery interval and snapshot timestamp separately. Do not treat snapshot age as measured data loss.

For a configuration fault, capture the existing value before modifying it and restore only that value. Keep diagnostic output and the post-change check. The [incident records](../results/incidents/) show how this was done in the lab.

## Account automation

The [main script](../tools/ad/Invoke-OfficeOpsLifecycle.ps1) is bound to DC01, the domain and the original AutomationLab OU GUID. A different lab needs its own reviewed scope and guards. Do not remove the checks to force the script to run.

From the script directory, with the benchmark OU and groups already configured, preview a new unused run ID:

```powershell
.\Invoke-OfficeOpsLifecycle.ps1 -Mode Generate -RunId demo01 -Population 20
.\Invoke-OfficeOpsLifecycle.ps1 -Mode Plan -RunId demo01 -Population 20
```

Generate writes a CSV locally; Plan does not change AD. The supported lifecycle is Onboard, repeated Onboard, Offboard and Cleanup. Changes require `-Apply`; cleanup only deletes matching disabled benchmark users. Read the output before proceeding to another stage. If a run fails, inspect the account and its log rather than rerunning or deleting the OU wholesale.

The [comparison variant](../tools/ad/Compare-OfficeOpsLifecycle.ps1) also accepts a population of three. See the [benchmark notes](../results/automation/README.md) for results and limitations.
