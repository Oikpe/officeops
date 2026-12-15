#!/usr/bin/env python3

import base64
import getpass
import json
import sys
import urllib.request
import urllib.error

BASE = "http://127.0.0.1/api.php/v1"
headers = {"Content-Type": "application/json"}
apply = "--apply" in sys.argv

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
    rows = api(f"{kind}?range=0-499")
    if not isinstance(rows, list) or len(rows) >= 500:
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

def create(kind, fields):
    result = api(kind, "POST", {"input": fields})
    return int(result["id"])

def update(kind, rid, fields):
    api(f"{kind}/{rid}", "PUT", {
        "input": {"id": rid, **fields}
    })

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

    groups = inventory("Group")
    categories = inventory("ITILCategory")
    slas = inventory("SLA")

    existing = inventory("RuleTicket")
    criteria_rows = inventory("RuleCriteria")
    action_rows = inventory("RuleAction")

    l1 = find_id(groups, "Service Desk - L1")
    l2 = find_id(groups, "Infrastructure - L2")

    l1_categories = [
        "Password Reset",
        "Account Lockout",
        "Access and Permissions",
        "DNS Resolution",
        "DHCP and IP Addressing",
        "Network Connectivity",
        "Workstation and Group Policy",
        "Shared Folder Access"
    ]

    l2_categories = [
        "Server and Application Services",
        "Backup and Data Recovery"
    ]

    rules = []

    for name, names, gid in [
        ("OfficeOps - Route to L1", l1_categories, l1),
        ("OfficeOps - Route to L2", l2_categories, l2)
    ]:
        rules.append((
            name,
            [
                ("itilcategories_id", find_id(categories, cat))
                for cat in names
            ],
            [("_groups_id_assign", gid)]
        ))

    for label, priorities in [
        ("P1 Critical", [6, 5]),
        ("P2 High", [4]),
        ("P3 Medium", [3]),
        ("P4 Low", [2, 1])
    ]:
        tto = find_id(slas, f"{label} - TTO")
        ttr = find_id(slas, f"{label} - TTR")

        rules.append((
            f"OfficeOps - SLA {label}",
            [("priority", p) for p in priorities],
            [("slas_id_tto", tto), ("slas_id_ttr", ttr)]
        ))

    print("PASS: Required objects located")

    verified = []

    for name, criteria, actions in rules:

        matches = [
            row for row in existing
            if row["name"] == name
            and row["sub_type"] == "RuleTicket"
            and int(row["entities_id"]) == 0
        ]

        if len(matches) > 1:
            raise RuntimeError(f"Duplicate rule: {name}")

        if not apply:
            print(f"PLAN | {name}")
            continue

        desired = {
            "name": name,
            "sub_type": "RuleTicket",
            "entities_id": 0,
            "is_recursive": 0,
            "match": "OR",
            "condition": 1
        }

        if matches:
            rid = int(matches[0]["id"])
        else:
            rid = create("RuleTicket", {
                **desired,
                "is_active": 0
            })

        rule = api(f"RuleTicket/{rid}")

        for key, value in desired.items():
            if str(rule.get(key)) != str(value):
                raise RuntimeError(f"{name}: mismatch {key}")

        expected_c = {
            (field, "0", str(value))
            for field, value in criteria
        }

        expected_a = {
            (field, "assign", str(value))
            for field, value in actions
        }

        def current_children(kind):
            return [
                row for row in inventory(kind)
                if int(row["rules_id"]) == rid
            ]

        def criterion_key(row):
            return (
                row["criteria"],
                str(row["condition"]),
                str(row["pattern"])
            )

        def action_key(row):
            return (
                row["field"],
                row["action_type"],
                str(row["value"])
            )

        def reconcile(kind, expected, key_fn, fields):
            rows = current_children(kind)
            actual = {key_fn(row) for row in rows}

            if len(rows) != len(actual) or actual - expected:
                raise RuntimeError(
                    f"{name}: conflicting {kind}"
                )

            for values in sorted(expected - actual):
                create(kind, {
                    "rules_id": rid,
                    **dict(zip(fields, values))
                })

            rows = current_children(kind)

            if (
                {key_fn(row) for row in rows} != expected
                or len(rows) != len(expected)
            ):
                raise RuntimeError(
                    f"{name}: {kind} validation failed"
                )

        reconcile(
            "RuleCriteria", expected_c, criterion_key,
            ["criteria", "condition", "pattern"]
        )

        reconcile(
            "RuleAction", expected_a, action_key,
            ["field", "action_type", "value"]
        )

        verified.append((rid, name))
        print(f"VERIFIED | ID={rid} | {name}")

    if apply:
        for rid, name in verified:
            update("RuleTicket", rid, {"is_active": 1})

            if int(api(f"RuleTicket/{rid}")["is_active"]) != 1:
                raise RuntimeError(f"Activation failed: {name}")

            print(f"PASS | ACTIVE | {name}")

        print(f"PASS: {len(verified)}/6 rules verified")
    else:
        print("DRY RUN: No configuration changed")

finally:
    api("killSession")
