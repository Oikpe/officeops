# Lab stabilization - 2026-12-13

## Windows licensing
- Windows 11 Enterprise Evaluation activated successfully.
- Evaluation expires on 2027-03-13.
- Temporary NAT adapter removed after activation.
- Activation retained after isolated cold boot.
- AD secure channel remained healthy.

## Network management
- CL01 DHCP reservation: 10.77.10.100.
- MAC: 52-54-00-77-10-11.
- CL01 DNS A record: 10.77.10.100.
- No additional CL01 NAT A record observed.
- DC01 RDP relay: localhost TCP 13390.
- CL01 RDP relay: localhost TCP 13391.

## Launcher improvements
- Scoped internal bridge forwarding automated.
- CL01 RDP relay integrated into launcher.
- Original launchers backed up.
- Bash syntax validation passed.

## Pending validation
- Cold boot with modified launchers.
- Retirement of manually started CL01 relay.
- Actual 900-second workstation inactivity lock.
