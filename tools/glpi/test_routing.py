#!/usr/bin/env python3

import base64
import getpass
import json
import sys
import urllib.request
import urllib.error
from datetime import datetime

BASE = "http://127.0.0.1/api.php/v1"
headers = {"Content-Type": "application/json"}

def api(path, method="GET", data=None, extra=None):
    request = urllib.request.Request(
        f"{BASE}/{path}",
        data=json.dumps(data).encode() if data is not None else None,
        headers={**headers, **(extra or {})},
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            return json.loads(body) if body else None
    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"{method} {path}: HTTP {error.code}\n"
            f"{error.read().decode()[:500]}"
        ) from None

def inventory(kind):
    rows = api(f"{kind}?range=0-99")
    if not isinstance(rows, list) or len(rows) >= 100:
        raise RuntimeError(f"Unexpected inventory: {kind}")
    return rows

def find_id(rows, name):
    matches = [
        row for row in rows
        if row["name"] == name
        and int(row["entities_id"]) == 0
    ]
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one: {name}")
    return int(matches[0]["id"])

password = getpass.getpass("GLPI admin password: ")
auth = base64.b64encode(f"glpi:{password}".encode()).decode()

session = api("initSession", extra={
    "Authorization": f"Basic {auth}"
})

headers["Session-Token"] = session["session_token"]
del password, auth

try:
    api("changeActiveEntities", "POST", {
        "entities_id": 0,
        "is_recursive": False
    })

    categories = inventory("ITILCategory")
    groups = inventory("Group")
    slas = inventory("SLA")
    tickets = inventory("Ticket")

    cases = [
        ("QA-01", "Server and Application Services",
         5, 1, "Infrastructure - L2", "P1 Critical", 4),

        ("QA-02", "Network Connectivity",
         4, 1, "Service Desk - L1", "P2 High", 8),

        ("QA-03", "DNS Resolution",
         3, 1, "Service Desk - L1", "P3 Medium", 24),

        ("QA-04", "Password Reset",
         2, 2, "Service Desk - L1", "P4 Low", 48),

        ("QA-05", "Backup and Data Recovery",
         1, 1, "Infrastructure - L2", "P4 Low", 48)
    ]

    passed = 0
    print("Test started:", datetime.now().isoformat())

    for code, category, priority, kind, group, sla, hours in cases:

        name = f"[OfficeOps {code}] {category}"

        cid = find_id(categories, category)
        gid = find_id(groups, group)
        tto = find_id(slas, f"{sla} - TTO")
        ttr = find_id(slas, f"{sla} - TTR")

        existing = [
            row for row in tickets
            if row["name"] == name
            and int(row["entities_id"]) == 0
        ]

        if len(existing) > 1:
            raise RuntimeError(f"Duplicate test ticket: {name}")

        if existing:
            tid = int(existing[0]["id"])
            action = "REUSED"
        else:
            result = api("Ticket", "POST", {
                "input": {
                    "name": name,
                    "content": (
                        "Synthetic functional test of native "
                        "OfficeOps ticket routing and SLA rules. "
                        "No real service outage is claimed."
                    ),
                    "entities_id": 0,
                    "itilcategories_id": cid,
                    "type": kind,
                    "urgency": priority,
                    "impact": priority,
                    "priority": priority
                }
            })

            tid = int(result["id"])
            action = "CREATED"

        ticket = api(f"Ticket/{tid}")

        actors = api(
            f"Ticket/{tid}/Group_Ticket?range=0-99"
        )

        assigned = {
            int(row["groups_id"])
            for row in actors
            if int(row["type"]) == 2
        }

        actual_priority = int(ticket["priority"])
        actual_tto = int(ticket["slas_id_tto"])
        actual_ttr = int(ticket["slas_id_ttr"])

        deadline = ticket.get("time_to_resolve")
        duration = None

        if deadline and ticket.get("date"):
            duration = (
                datetime.fromisoformat(deadline)
                - datetime.fromisoformat(ticket["date"])
            ).total_seconds() / 3600

        checks = {
            "category": int(ticket["itilcategories_id"]) == cid,
            "priority": actual_priority == priority,
            "assigned_group": assigned == {gid},
            "sla_tto": actual_tto == tto,
            "sla_ttr": actual_ttr == ttr,
            "ttr_deadline": (
                duration is not None
                and abs(duration - hours) < 0.001
            )
        }

        success = all(checks.values())
        passed += int(success)

        print(
            f"{'PASS' if success else 'FAIL'} | "
            f"{code} | {action} | Ticket ID={tid}"
        )

        print(
            f"  Priority={actual_priority} "
            f"Groups={sorted(assigned)} "
            f"TTO={actual_tto} TTR={actual_ttr} "
            f"DeadlineHours={duration}"
        )

        for check, ok in checks.items():
            if not ok:
                print(f"  FAILED CHECK: {check}")

    print(f"RESULT: {passed}/{len(cases)} functional tests passed")

finally:
    api("killSession")

sys.exit(0 if passed == len(cases) else 1)
