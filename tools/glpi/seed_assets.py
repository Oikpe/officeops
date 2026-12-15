#!/usr/bin/env python3

import base64
import getpass
import json
import sys
import urllib.request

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

    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read()
        return json.loads(body) if body else None

assets = [
    {
        "name": "DC01",
        "entities_id": 0,
        "comment": (
            "OfficeOps lab virtual machine. "
            "Windows Server 2025 Standard Evaluation. "
            "AD DS, DNS and DHCP. "
            "IP: 10.77.10.10/24. "
            "2 vCPU, 4 GiB RAM, 64 GiB virtual disk. "
            "Hypervisor: QEMU/KVM."
        )
    },
    {
        "name": "OPS01",
        "entities_id": 0,
        "comment": (
            "OfficeOps lab virtual machine. "
            "Ubuntu 24.04.5 LTS. "
            "GLPI, Apache, PHP and MariaDB. "
            "2 vCPU, 3 GiB RAM, 40 GiB virtual disk. "
            "Hypervisor: QEMU/KVM."
        )
    }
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

    existing = api("Computer?range=0-99")

    if not isinstance(existing, list) or len(existing) >= 100:
        raise RuntimeError("Unexpected asset inventory")

    verified = 0

    for desired in assets:
        name = desired["name"]

        matches = [
            item for item in existing
            if item["name"] == name
            and int(item["entities_id"]) == 0
        ]

        if len(matches) > 1:
            raise RuntimeError(f"Duplicate asset: {name}")

        if matches:
            aid = matches[0]["id"]
            current = api(f"Computer/{aid}")

            changed = any(
                str(current.get(k)) != str(v)
                for k, v in desired.items()
            )

            action = "UPDATED" if changed else "UNCHANGED"
        else:
            action = "CREATED"

        if not apply:
            print(f"PLAN | {action} | {name}")
            continue

        if action == "CREATED":
            result = api("Computer", "POST", {
                "input": desired
            })
            aid = result["id"]

        elif action == "UPDATED":
            api(f"Computer/{aid}", "PUT", {
                "input": {"id": aid, **desired}
            })

        actual = api(f"Computer/{aid}")

        for key, value in desired.items():
            if str(actual.get(key)) != str(value):
                raise RuntimeError(f"{name}: mismatch {key}")

        verified += 1
        print(f"PASS | {action} | ID={aid} | {name}")

    if apply:
        print(f"PASS: {verified}/{len(assets)} assets verified")
    else:
        print("DRY RUN: No changes made")

finally:
    api("killSession")
