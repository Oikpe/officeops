# Lab setup

The original lab runs in Ubuntu under WSL2 on a Windows 11 laptop with 32 GiB RAM. QEMU/KVM provides the virtual machines. This is a reconstruction guide: VM launchers, installation media and complete configuration exports are not included, and a fresh build from these notes has not been tested.

## Network

| Node | IPv4 | Assignment |
| --- | --- | --- |
| br-officeops | 10.77.10.1/24 | Linux bridge |
| DC01 | 10.77.10.10/24 | Static |
| OPS01 | 10.77.10.20/24 | Static |
| CL01 | 10.77.10.100/24 | DHCP reservation |
| DHCP pool | 10.77.10.100–199 | 24-hour lease |

Use a dedicated bridge with a TAP interface per guest, separate from the physical LAN. Do not advertise a default router in the DHCP scope. Any temporary guest internet access for package installation should be limited and removed afterward.

Before starting QEMU, check `/dev/kvm` access and available RAM and storage. The original build allocates 4 GiB to DC01, 3 GiB to OPS01 and 4 GiB to CL01. Backup disks grow separately from the system disks.

```bash
ip -br addr
bridge link show master br-officeops
pgrep -af '[q]emu-system'
```

## DC01 — Windows Server

Install Windows Server 2025, assign the static address, then install AD DS and DNS and promote DC01 to the first controller of `officeops.test` (NetBIOS `OFFICEOPS`). Use licensed or evaluation media and supply administrator and recovery credentials interactively.

| DHCP setting | Value |
| --- | --- |
| Scope | 10.77.10.0/24 |
| DNS server (option 6) | 10.77.10.10 |
| DNS suffix (option 15) | officeops.test |
| Router | Not configured |
| Interface binding | OfficeOps-LAN only |

Authorize DHCP in AD. For CL01, use the actual client MAC address when creating the reservation.

Create the OfficeOps OU with Finance, Operations, IT, Workstations, Helpdesk, Service Accounts and Support Accounts. Department groups:

| Group | Employee count |
| --- | ---: |
| GG_Finance_Users | 8 |
| GG_Operations_Users | 8 |
| GG_IT_Users | 4 |

Delegate Operations password resets to `GG_Helpdesk_Reset`, without granting domain-wide administrator rights. Keep the L1 and L2 support identities separate from regular employees. Link the workstation security policy to Workstations OU; the tested configuration used a 900-second inactivity timeout.

Join CL01 to the domain when it is bootable, and validate standard-user sign-in and Group Policy. The original CL01 passed earlier checks but is currently offline; see the [client test](../results/network/cl01-validation.md).

## OPS01 — Ubuntu and Samba

Install Ubuntu 24.04, configure its static address and use DC01 as DNS. Check domain SRV records and time synchronization before joining the domain. Required packages include Samba, Winbind, Kerberos tools, smbclient and ACL utilities.

Key Samba settings from the working build:

```ini
[global]
    workgroup = OFFICEOPS
    realm = OFFICEOPS.TEST
    security = ADS
    netbios name = OPS01
    idmap config * : backend = tdb
    idmap config * : range = 10000-99999
    idmap config OFFICEOPS : backend = rid
    idmap config OFFICEOPS : range = 100000-999999
    server min protocol = SMB2_02
    smb ports = 445
    map to guest = Never
```

This is a configuration excerpt, not a drop-in `smb.conf`. Bind Samba to the actual lab interface, configure the Kerberos realm, and keep the ID mapping ranges stable once file ownership is established.

The successful join used an authorized Kerberos context:

```bash
sudo net ads join -U Administrator --use-kerberos=required \
    -S dc01.officeops.test dnshostname=ops01.officeops.test --no-dns-updates
sudo net ads testjoin
sudo wbinfo -t
```

With `--no-dns-updates`, add or verify the OPS01 DNS record separately. Create Finance, Operations and IT directories under `/srv/officeops/shares`, owned by the corresponding domain groups. The tested directory mode was `2770`, file mode `0660`, with default department ACLs and matching Samba share restrictions. Test access through SMB, not just local filesystem permissions.

OPS01 uses DC01 for internal time. The lab required a 15-second timesyncd root-distance limit because DC01 advertised high root dispersion; do not treat this as a production time configuration.

## GLPI

Install GLPI (tested version 11.0.14) with Apache, PHP and MariaDB. Use the public document root and a local database with a restricted application account. Keep management and API access on the lab's local path rather than exposing them to the internet.

Configure LDAP integration over LDAPS, trust the lab CA, and use a restricted bind identity. Import employee and support identities from the OfficeOps OU, excluding the bind account. Validate LDAP authentication before provisioning groups and roles.

The [Python tools](../tools/glpi/) provision groups, categories, assets, SLAs and routing rules, then map the employee and technician identities. Check each script's arguments before applying changes. Provision groups and categories before rules; provision SLAs before routing tests.

The scripts use the legacy REST API on OPS01 and prompt for an admin password. Limit credential-based API login to provisioning and turn it off afterward. GLPI groups are explicitly managed, not automatically synchronized from AD groups.

## Backup disks

| Server | Disk | Use |
| --- | --- | --- |
| DC01 | 64 GiB virtual disk, NTFS B: | Windows System State |
| OPS01 | 4 GiB virtual disk, ext4 | Restic repository |

Verify disk identity before initializing or formatting. The OPS01 backup mount is `/mnt/officeops-backup`, with the Restic repository under `restic/`. Keep a separate recovery credential outside the guest and Git. Both disks are on the same physical laptop, so they do not protect against host loss.

See [Operations](operations.md) for checks, recovery and account automation.
