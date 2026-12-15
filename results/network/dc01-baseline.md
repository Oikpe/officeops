# DC01 deployment baseline

Date: 2026-12-10

## Infrastructure

- QEMU/KVM on Ubuntu 24.04 WSL2
- Windows Server 2025 Standard Evaluation
- DC01: 2 vCPU, 4096 MiB RAM, 64 GiB disk
- OVMF UEFI firmware
- Windows activation verified

## Network

- Bridge: br-officeops
- TAP: tap-oo-dc01
- Subnet: 10.77.10.0/24
- DC01: 10.77.10.10
- DNS: 10.77.10.10
- Default gateway: None
- Management: loopback RDP TCP 13390

Bridge membership verified.
Containerlab dnsmasq uses a separate network namespace.
No DHCP listener detected in the host namespace.
IPv4 and IPv6 forwarding remain enabled.
Complete Layer 3 isolation remains untested.

## Active Directory and DNS

- Domain: officeops.test
- NetBIOS: OFFICEOPS
- Functional levels: Windows Server 2025
- AD DS, DNS, KDC and Netlogon running
- DNS A and LDAP SRV records verified
- SYSVOL and NETLOGON available

## Identity management

| Department | Employees |
|------------|-----------|
| Finance | 8 |
| Operations | 8 |
| IT | 4 |
| Total | 20 |

Departmental security group memberships verified.

## DHCP

- Scope: 10.77.10.0/24
- Pool: 10.77.10.100 - 10.77.10.199
- State: Active
- Lease duration: 24 hours
- Free addresses at activation: 100
- Active leases at activation: 0
- DNS option: 10.77.10.10
- Domain option: officeops.test
- Router option: Not configured

Client lease acquisition remains untested.

## Group Policy

- GPO: Workstation-Security-Baseline
- GUID: 6d8ba0aa-4791-4ac0-a232-84ace38e9477
- Target: Workstations OU
- Registry value: InactivityTimeoutSecs
- Type: DWORD
- Value: 900 seconds
- Link enabled: Yes
- Computer AD/SYSVOL versions: 1/1

Client-side application remains untested.

## Delegated helpdesk

Account: helpdesk.l1
Group: GG_Helpdesk_Reset
Delegation: Reset Password on Operations OU users

| Test | Expected | Observed | Result |
|------|----------|----------|--------|
| Operations reset | Allowed | Successful | PASS |
| Finance reset | Denied | UnauthorizedAccessException | PASS |
| IT reset | Denied | Access denied | PASS |
| Domain Admin membership | Absent | Not listed | PASS |
| Enterprise Admin membership | Absent | Not listed | PASS |

Positive test timestamp:
2026-12-10 20:08:01 (guest clock).

The helpdesk account is separate from the 20 employees.

## Client preparation

- SWTPM 0.7.3 installed
- QEMU TPM emulator backend supported
- Five packages installed
- No packages upgraded or removed

## Outstanding validation

- Windows 11 deployment
- DHCP lease acquisition
- Domain join and authentication
- Client-side GPO application
- Layer 3 network isolation
- Concurrent VM resource consumption
- Legacy restricted QEMU NAT configuration
- Virtual TPM integration

## Evidence provenance

Summary of observed terminal output and screenshots.
Not a raw terminal transcript.
Guest timestamps recorded as displayed.
No credentials included.
