# M4 - Service Recovery and Time Synchronization

Date: 2026-12-15

## Samba Service Recovery

- Controlled service outage: PASS
- SMB TCP 445 unavailable during outage: PASS
- Service start command duration: 0.049 seconds
- SMB connectivity restored: PASS
- Samba process response: PASS
- AD machine trust: PASS
- GLPI HTTP 200: PASS

## Time Synchronization

- Internal NTP source: 10.77.10.10
- NTPSynchronized: yes
- Observed offset: +318.955 ms
- Network delay: 767 microseconds
- Root distance: 10.053009 seconds
- RootDistanceMaxSec: 15 seconds

The relaxed root-distance threshold is specific
to this isolated lab. External UTC accuracy
has not been established.

## Restic Recovery Authentication

- Interactive repository authentication: PASS
- Snapshot 663cd8b8 accessible: PASS
- Independent credential storage requires
  operator confirmation.

## Limitations

Service start duration is not total downtime.
Full server recovery has not been demonstrated.
