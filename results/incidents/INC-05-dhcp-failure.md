# INC-005 - DHCP Client Connectivity Failure

- GLPI ticket: 11
- Status: Solved
- Exercise date: 2026-12-15
- Service: Windows DHCP Server on DC01
- Client: Temporary Linux network namespace
- DHCP scope: 10.77.10.100-199/24

## Diagnosis and recovery

At 12:25:33 WIB, the isolated client attempted DHCP discovery
without a connection to br-officeops. Discovery timed out
after 15 seconds and no IPv4 address was assigned.

At 12:25:48 WIB, the client was attached to the lab bridge.
DHCP acquisition completed in 6.489 seconds.

## Verification

- Assigned address: 10.77.10.101/24
- DHCP server: 10.77.10.10
- DNS server: 10.77.10.10
- DNS domain: officeops.test
- Lease duration: 86400 seconds
- Ping: 2/2 received, zero packet loss
- Renewal: reason=RENEW, DHCP ACK message type 5
- Temporary namespace removed at 12:26:01 WIB

## Limitations

Client-side connectivity fault, not DHCP server failure.
Windows CL01 and external DHCP leakage were not tested.
Ticket registered retrospectively after technical validation.
No requester acceptance or contemporaneous SLA claim.
