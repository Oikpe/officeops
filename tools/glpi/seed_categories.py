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

categories = [
    ("IAM-01", "Password Reset", 0, 1),
    ("IAM-02", "Account Lockout", 1, 0),
    ("IAM-03", "Access and Permissions", 1, 1),
    ("NET-01", "DNS Resolution", 1, 0),
    ("NET-02", "DHCP and IP Addressing", 1, 0),
    ("NET-03", "Network Connectivity", 1, 0),
    ("END-01", "Workstation and Group Policy", 1, 1),
    ("SRV-01", "Server and Application Services", 1, 1),
    ("FS-01", "Shared Folder Access", 1, 1),
    ("BAK-01", "Backup and Data Recovery", 1, 1)
]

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

    existing = api("ITILCategory?range=0-99")

    if not isinstance(existing, list) or len(existing) >= 100:
        raise RuntimeError("Unexpected category inventory")

    verified = 0

    for code, name, incident, request in categories:

        desired = {
            "name": name,
            "code": code,
            "entities_id": 0,
            "itilcategories_id": 0,
            "is_recursive": 0,
            "is_incident": incident,
            "is_request": request,
            "is_helpdeskvisible": 1,
            "is_problem": 0,
            "is_change": 0
        }

        matches = [
            item for item in existing
            if int(item["entities_id"]) == 0
            and int(item["itilcategories_id"]) == 0
            and (item["name"] == name or item.get("code") == code)
        ]

        if len(matches) > 1:
            raise RuntimeError(f"Duplicate category: {name}")

        def differences(actual):
            return [
                key for key, value in desired.items()
                if str(actual.get(key)) != str(value)
            ]

        if matches:
            cid = matches[0]["id"]
            current = api(f"ITILCategory/{cid}")
            changes = differences(current)
            action = "UPDATED" if changes else "UNCHANGED"
        else:
            cid = None
            action = "CREATED"

        if not apply:
            print(f"PLAN | {action} | {code} | {name}")
            continue

        if action == "CREATED":
            result = api("ITILCategory", "POST", {
                "input": desired
            })
            cid = result["id"]

        elif action == "UPDATED":
            api(f"ITILCategory/{cid}", "PUT", {
                "input": {"id": cid, **desired}
            })

        actual = api(f"ITILCategory/{cid}")
        mismatches = differences(actual)

        if mismatches:
            raise RuntimeError(f"{name}: mismatch {mismatches}")

        verified += 1
        print(f"PASS | {action} | ID={cid} | {code} | {name}")

    if apply:
        print(f"PASS: {verified}/{len(categories)} categories verified")
    else:
        print("DRY RUN: No configuration changed")

finally:
    api("killSession")
