# CL01 Workstation Integration

Date: 2026-12-12

## Workstation baseline
- Windows 11 Enterprise Evaluation
- OS version: 10.0.26300
- QEMU/KVM, 2 vCPU, 4 GiB RAM
- UEFI Secure Boot: True
- TPM present and ready: True
- Hostname: CL01
- MAC: 52:54:00:77:10:11

## Network validation
- DHCP enabled: True
- Assigned IPv4: 10.77.10.100/24
- DHCP server: 10.77.10.10
- DNS server: 10.77.10.10
- DNS suffix: officeops.test
- Default gateway: none
- DC01 DNS resolution: PASS
- LDAP SRV discovery: PASS
- TCP 88, 389, 445: PASS

## Domain integration
- Domain: officeops.test
- Domain join: successful
- PartOfDomain: True
- Secure channel: healthy
- Computer and user policy refresh: successful
- Workstation-Security-Baseline: applied
- Default Domain Policy: applied
- InactivityTimeoutSecs: 900
- Employee console login: officeops\ops.user01
- Logon server: \\DC01

## Operational notes
- Initial DHCP failure resolved by restoring
  the scoped OfficeOps bridge forwarding rule.
- RDP management available through localhost.
- Forwarding and RDP relay persistence pending.
- Windows activation remains in Notification mode.
- Actual inactivity lock timing remains untested.

Evidence source: observed PowerShell output
and authenticated workstation screenshots.
