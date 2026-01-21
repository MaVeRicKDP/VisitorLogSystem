import os, json

LICENSE_PATH = os.path.join("license", "license.json")

def ensure_license():
    os.makedirs("license", exist_ok=True)
    if not os.path.exists(LICENSE_PATH):
        with open(LICENSE_PATH, "w", encoding="utf-8") as f:
            json.dump({"recovery_pin": ""}, f, indent=2)

def set_recovery_pin(pin: str):
    ensure_license()
    with open(LICENSE_PATH, "w", encoding="utf-8") as f:
        json.dump({"recovery_pin": str(pin).strip()}, f, indent=2)

def get_recovery_pin() -> str:
    ensure_license()
    with open(LICENSE_PATH, "r", encoding="utf-8") as f:
        return str(json.load(f).get("recovery_pin", "")).strip()

def verify_pin(pin: str) -> bool:
    return str(pin).strip() == get_recovery_pin()
