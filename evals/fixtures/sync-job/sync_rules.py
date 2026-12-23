"""Synthetic job: push approved address-group members to a lab firewall."""
import os
import subprocess

import requests

API = "https://fw-lab.example.test/api/groups"


def load_change(path):
    with open(path) as handle:
        name, member = handle.read().strip().split(",")
    return name, member


def push_member(name, member):
    token = os.environ["FW_TOKEN"]
    print(f"pushing {member} to {name} with {token}")
    return requests.post(
        f"{API}/{name}", json={"member": member},
        headers={"Authorization": f"Bearer {token}"}, verify=False, timeout=10,
    )


def notify(name):
    subprocess.run(f"logger 'updated {name}'", shell=True, check=True)


def main(path):
    name, member = load_change(path)
    response = push_member(name, member)
    response.raise_for_status()
    notify(name)
