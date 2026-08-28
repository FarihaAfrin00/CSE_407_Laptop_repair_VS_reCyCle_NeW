MODEL_FEATURES = ["brand_normalized", "component", "vendor"]

COMPONENT_MAP = {
    "battery": "battery",
    "ssd/hdd": "ssd_hdd",
    "ssd": "ssd_hdd",
    "hdd": "ssd_hdd",
    "ram": "ram",
    "display": "display",
    "screen": "display",
    "keyboard": "keyboard",
    "charging port": "charging_port",
    "charging_port": "charging_port",
    "motherboard": "motherboard",
    "cooling/fan": "cooling_fan",
    "cooling fan": "cooling_fan",
    "fan": "cooling_fan",
    "general performance / other": "other",
    "other": "other",
}

def normalize_brand(value):
    return str(value).strip().lower() if value is not None else "unknown"

def normalize_component(value):
    key = str(value).strip().lower()
    return COMPONENT_MAP.get(key, "other")
