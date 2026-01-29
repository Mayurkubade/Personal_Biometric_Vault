import os
import json
from datetime import datetime

OWNER_FILE = "security/owner_identity.json"


def owner_already_exists():
    return os.path.exists(OWNER_FILE)


def get_owner_name():
    if owner_already_exists():
        raise Exception("Owner already enrolled. Re-enrollment is not allowed.")

    owner_name = input("Enter Owner Name: ").strip()

    if not owner_name:
        raise ValueError("Owner name cannot be empty.")

    owner_data = {
        "owner_name": owner_name,
        "enrolled_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    os.makedirs("security", exist_ok=True)

    with open(OWNER_FILE, "w") as file:
        json.dump(owner_data, file, indent=4)

    print(f"[SECURE] Owner '{owner_name}' enrolled successfully.")
    return owner_name
