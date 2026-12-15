# M5 - Active Directory Lifecycle Automation

Test date: 2026-12-15.

## Environment

- Windows Server 2025, DC01
- 2 vCPU, 4 GiB RAM
- Windows PowerShell and Active Directory module
- Dedicated AutomationLab OU
- Three isolated benchmark security groups

## Results

- Pilot: 20 accounts, all four lifecycle stages passed.
- Scalability: 20, 100 and 500 accounts, three trials each.
- Total benchmark accounts provisioned: 1860.
- Successful lifecycle result rows: 7440.
- Recorded benchmark failures: 0.
- Duplicate result rows: 0.
- Remaining benchmark accounts after cleanup: 0.

## Median wall-clock duration (seconds)

| Accounts | Create | NoChange | Disable | Delete |
| --- | ---: | ---: | ---: | ---: |
| 20 | 3.927 | 1.707 | 2.623 | 2.048 |
| 100 | 19.540 | 8.545 | 17.316 | 9.717 |
| 500 | 101.128 | 40.950 | 62.350 | 49.131 |

## Manual comparison

- Population: 3 accounts per method.
- Manual elapsed time: 21.469 seconds.
- Automated elapsed time: 0.837 seconds.
- Observed speedup: 25.66x.
- Observed elapsed-time reduction: 96.1%.

## Limitations

- Synthetic accounts in an isolated lab.
- Manual comparison uses one small trial and includes operator
  interaction. Learning and ordering effects are uncontrolled.
- Results are not production performance guarantees.
- Failure-injection and partial-failure rollback were not tested.
- No claim of 500 concurrently active users or endpoints.
- Raw transcript retained outside Git pending publication review.
- Automation OU GUID is lab-specific.
