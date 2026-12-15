#!/usr/bin/env python3

import base64
import getpass
import json
import urllib.request
import urllib.error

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

    roles = [
        (28, "helpdesk.l1", 4, "Service Desk - L1"),
        (27, "infra.l2", 5, "Infrastructure - L2")
    ]

    profile = api("Profile/6")

    if profile["name"] != "Technician":
        raise RuntimeError("Technician profile mismatch")

    plan = []

    print("=== PREFLIGHT ===")

    for uid, name, gid, group_name in roles:
        user = api(f"User/{uid}")
        group = api(f"Group/{gid}")

        if (
            user["name"] != name
            or int(user["authtype"]) != 3
            or int(user["auths_id"]) != 1
            or int(user["is_active"]) != 1
            or int(user["is_deleted"]) != 0
        ):
            raise RuntimeError(f"Invalid LDAP user: {name}")

        if (
            group["name"] != group_name
            or int(group["entities_id"]) != 0
        ):
            raise RuntimeError(f"Group mismatch: {group_name}")

        profiles = inventory(f"User/{uid}/Profile_User")
        groups = inventory(f"User/{uid}/Group_User")

        current_profiles = sorted(
            int(row["profiles_id"]) for row in profiles
        )

        current_groups = sorted(
            int(row["groups_id"]) for row in groups
        )

        if current_profiles not in ([1], [1, 6]):
            raise RuntimeError(f"Unexpected profiles: {name}")

        if any(
            int(row["entities_id"]) != 0
            or int(row["is_recursive"]) != 0
            for row in profiles
        ):
            raise RuntimeError(f"Unexpected entity access: {name}")

        if current_groups not in ([], [gid]):
            raise RuntimeError(f"Unexpected groups: {name}")

        plan.append((
            uid, name, gid, group_name,
            6 in current_profiles,
            gid in current_groups
        ))

        print(f"PASS | PREFLIGHT | {name}")

    print("\n=== ROLE ASSIGNMENT ===")

    for uid, name, gid, group_name, has_profile, has_group in plan:

        if not has_profile:
            api("Profile_User", "POST", {
                "input": {
                    "users_id": uid,
                    "profiles_id": 6,
                    "entities_id": 0,
                    "is_recursive": 0,
                    "is_dynamic": 0
                }
            })
            print(f"CREATED | {name} | Technician")

        if not has_group:
            api("Group_User", "POST", {
                "input": {
                    "users_id": uid,
                    "groups_id": gid,
                    "is_dynamic": 0,
                    "is_manager": 0,
                    "is_userdelegate": 0
                }
            })
            print(f"CREATED | {name} | {group_name}")

        profiles = inventory(f"User/{uid}/Profile_User")
        groups = inventory(f"User/{uid}/Group_User")

        assert sorted(
            int(row["profiles_id"]) for row in profiles
        ) == [1, 6], f"Profile verification failed: {name}"

        assert [
            int(row["groups_id"]) for row in groups
        ] == [gid], f"Group verification failed: {name}"

        assert all(
            int(row["entities_id"]) == 0
            and int(row["is_recursive"]) == 0
            for row in profiles
        ), f"Entity verification failed: {name}"

        print(f"PASS | VERIFIED | {name}")

    print("\nPASS: 2/2 technician authorizations verified")
    print("PASS: No Admin or Super-Admin profiles assigned")

finally:
    api("killSession")
