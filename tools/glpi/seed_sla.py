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

def upsert(kind, desired):
    inventory = api(f"{kind}?range=0-99")

    if not isinstance(inventory, list) or len(inventory) >= 100:
        raise RuntimeError(f"Unexpected {kind} inventory")

    matches = [
        row for row in inventory
        if row["name"] == desired["name"]
        and int(row["entities_id"]) == 0
    ]

    if len(matches) > 1:
        raise RuntimeError(f"Duplicate: {desired['name']}")

    def differences(actual):
        return [
            key for key, value in desired.items()
            if str(actual.get(key)) != str(value)
        ]

    if matches:
        item_id = matches[0]["id"]
        actual = api(f"{kind}/{item_id}")
        action = "UPDATED" if differences(actual) else "UNCHANGED"
    else:
        item_id = None
        action = "CREATED"

    if not apply:
        print(f"PLAN | {action} | {desired['name']}")
        return item_id

    if action == "CREATED":
        result = api(kind, "POST", {"input": desired})
        item_id = result["id"]

    elif action == "UPDATED":
        api(f"{kind}/{item_id}", "PUT", {
            "input": {"id": item_id, **desired}
        })

    actual = api(f"{kind}/{item_id}")
    mismatches = differences(actual)

    if mismatches:
        raise RuntimeError(
            f"{desired['name']}: mismatch {mismatches}"
        )

    print(f"PASS | {action} | ID={item_id} | {desired['name']}")
    return item_id

password = getpass.getpass("GLPI admin password: ")

auth = base64.b64encode(
    f"glpi:{password}".encode()
).decode()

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

    slm_id = upsert("SLM", {
        "name": "OfficeOps Service Levels",
        "entities_id": 0,
        "is_recursive": 0,
        "calendars_id": 0,
        "use_ticket_calendar": 0,
        "comment": "Internal lab service targets using elapsed time."
    })

    levels = [
        ("P1 Critical - TTO", 1, 15, "minute"),
        ("P1 Critical - TTR", 0, 4, "hour"),
        ("P2 High - TTO", 1, 30, "minute"),
        ("P2 High - TTR", 0, 8, "hour"),
        ("P3 Medium - TTO", 1, 2, "hour"),
        ("P3 Medium - TTR", 0, 24, "hour"),
        ("P4 Low - TTO", 1, 4, "hour"),
        ("P4 Low - TTR", 0, 48, "hour")
    ]

    for name, sla_type, duration, unit in levels:
        if slm_id is None:
            print(f"PLAN | CREATE | {name}")
            continue

        upsert("SLA", {
            "name": name,
            "entities_id": 0,
            "is_recursive": 0,
            "slms_id": slm_id,
            "type": sla_type,
            "number_time": duration,
            "definition_time": unit,
            "calendars_id": 0,
            "use_ticket_calendar": 0,
            "end_of_working_day": 0
        })

    if apply:
        print("PASS: SLM and 8 SLA definitions verified")
    else:
        print("DRY RUN: No configuration changed")

finally:
    api("killSession")
