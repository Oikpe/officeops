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
        BASE + "/" + path,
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

password = getpass.getpass("GLPI admin password: ")

credentials = base64.b64encode(
    f"glpi:{password}".encode()
).decode()

session = api("initSession", extra={
    "Authorization": f"Basic {credentials}"
})

headers["Session-Token"] = session["session_token"]
del password, credentials

print("PASS: API authentication")

groups = [
    ("Finance", "FIN",
     "Accounting and financial operations.",
     1, 0, 0, 0, 0, 1),

    ("Operations", "OPS",
     "Daily business operations and administration.",
     1, 0, 0, 0, 0, 1),

    ("IT", "IT",
     "Internal technology administration.",
     1, 0, 0, 0, 0, 1),

    ("Service Desk - L1", "SD-L1",
     "First-line support, incident triage and password resets.",
     0, 1, 1, 1, 0, 0),

    ("Infrastructure - L2", "INF-L2",
     "Escalated server, network, directory and recovery incidents.",
     0, 1, 1, 1, 1, 1)
]

try:
    api("changeActiveEntities", "POST", {
        "entities_id": 0,
        "is_recursive": False
    })

    existing = api("Group?range=0-99")

    if not isinstance(existing, list) or len(existing) >= 100:
        raise RuntimeError("Unexpected group inventory")

    for name, code, comment, req, obs, assign, task, mgr, items in groups:

        desired = {
            "name": name,
            "code": code,
            "comment": comment,
            "entities_id": 0,
            "groups_id": 0,
            "is_recursive": 0,
            "recursive_membership": 0,
            "is_requester": req,
            "is_watcher": obs,
            "is_assign": assign,
            "is_task": task,
            "is_notify": 1,
            "is_manager": mgr,
            "is_itemgroup": items,
            "is_usergroup": 1
        }

        matches = [
            g for g in existing
            if g["name"] == name
            and int(g["entities_id"]) == 0
            and int(g["groups_id"]) == 0
        ]

        if len(matches) > 1:
            raise RuntimeError(f"Duplicate group: {name}")

        if matches:
            gid = matches[0]["id"]

            api(f"Group/{gid}", "PUT", {
                "input": {"id": gid, **desired}
            })

            action = "UPDATED"
        else:
            result = api("Group", "POST", {
                "input": desired
            })

            gid = result["id"]
            action = "CREATED"

        actual = api(f"Group/{gid}")

        for key, expected in desired.items():
            received = actual.get(key)

            if isinstance(expected, int) and received is not None:
                received = int(received)

            if received != expected:
                raise RuntimeError(
                    f"{name}: {key}: "
                    f"expected {expected}, got {received}"
                )

        print(f"PASS | {action} | ID={gid} | {name}")

    print("PASS: All 5 groups verified")

finally:
    api("killSession")
