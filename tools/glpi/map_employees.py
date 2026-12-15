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

def inventory(path):
    rows = api(f"{path}?range=0-99")
    if not isinstance(rows, list) or len(rows) >= 100:
        raise RuntimeError(f"Unexpected inventory: {path}")
    return rows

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

    departments = [
        ("fin", "Finance", 1, 8),
        ("ops", "Operations", 2, 8),
        ("it", "IT", 3, 4)
    ]

    users = inventory("User")
    plan = []

    print("=== PREFLIGHT ===")

    for prefix, department, gid, count in departments:
        group = api(f"Group/{gid}")

        if group["name"] != department or int(group["entities_id"]) != 0:
            raise RuntimeError(f"Group mismatch: {department}")

        for number in range(1, count + 1):
            name = f"{prefix}.user{number:02d}"
            matches = [u for u in users if u["name"] == name]

            if len(matches) != 1:
                raise RuntimeError(f"User mismatch: {name}")

            uid = int(matches[0]["id"])
            user = api(f"User/{uid}")

            if (
                int(user["authtype"]) != 3
                or int(user["auths_id"]) != 1
                or int(user["is_active"]) != 1
                or int(user["is_deleted"]) != 0
            ):
                raise RuntimeError(f"Invalid LDAP user: {name}")

            memberships = inventory(f"User/{uid}/Group_User")
            existing = [int(row["groups_id"]) for row in memberships]

            if existing not in ([], [gid]):
                raise RuntimeError(
                    f"Unexpected membership: {name}: {existing}"
                )

            plan.append((name, uid, department, gid, bool(existing)))

    print(f"PASS: {len(plan)} employees validated")
    print("=== DEPARTMENT MAPPING ===")

    if not apply:
        for name, uid, department, gid, exists in plan:
            print(f"PLAN | {name} -> {department}")
        print("Dry run only. No changes made.")
    else:
        created = 0
        unchanged = 0

        for name, uid, department, gid, exists in plan:
            if not exists:
                api("Group_User", "POST", {
                    "input": {
                        "users_id": uid,
                        "groups_id": gid,
                        "is_dynamic": 0,
                        "is_manager": 0,
                        "is_userdelegate": 0
                    }
                })
                created += 1
                action = "CREATED"
            else:
                unchanged += 1
                action = "UNCHANGED"

            memberships = inventory(f"User/{uid}/Group_User")
            actual = [int(row["groups_id"]) for row in memberships]

            if actual != [gid]:
                raise RuntimeError(f"Verification failed: {name}")

            print(f"PASS | {action} | {name} -> {department}")

        print("\n=== SUMMARY ===")
        print(f"Created: {created}")
        print(f"Unchanged: {unchanged}")
        print("PASS: 20/20 department memberships verified")

finally:
    api("killSession")
