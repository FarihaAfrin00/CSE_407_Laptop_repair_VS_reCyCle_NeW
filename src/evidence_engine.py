from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SURVEY_PATH = ROOT / "data" / "research_evidence.csv"
VENDOR_PATH = ROOT / "data" / "vendor_evidence.csv"

def load_vendor_evidence():
    return pd.read_csv(VENDOR_PATH)

def lookup_evidence(vendor_df, component, vendor):
    if vendor == "unknown":
        return {
            "available": False, "vendor": "unknown", "component": component,
            "cost_rows": [], "lifetime_rows": [], "repair_conditions": [],
            "replacement_conditions": []
        }

    v = vendor_df[vendor_df["vendor"] == vendor].copy()
    comp = str(component).lower()

    aliases = {
        "ssd_hdd": ["SSD/HDD", "SSD / HDD"],
        "cooling_fan": ["Cooling/Fan", "Cooling / Fan"],
        "charging_port": ["Charging Port"],
        "battery": ["Battery (New Battery)", "Battery replacement"],
        "ram": ["RAM New 8GB DDR-4", "RAM upgrade"],
        "display": ["Display for change", "Display"],
        "keyboard": ["Keyboard New (No repair)", "Keyboard"],
        "motherboard": ["Motherboard", "Major repair"],
        "other": ["Other common repair", "Major repair"],
    }
    names = aliases.get(comp, [])
    rows = v[v["normalized_item"].isin([x.lower() for x in names])]

    cost_rows = v[(v["section"] == "Q2 Table - Cost") & v["normalized_item"].isin([x.lower() for x in names])]
    lifetime_rows = v[(v["section"] == "Q3 Table - Lifetime") & v["normalized_item"].isin([x.lower() for x in names])]

    repair_conditions = v[(v["section"] == "Q5 - Recommend REPAIR when")]["detail"].dropna().tolist()
    replacement_conditions = v[(v["section"] == "Q5 - Recommend REPLACEMENT when")]["detail"].dropna().tolist()

    return {
        "available": bool(len(cost_rows) or len(lifetime_rows)),
        "vendor": vendor,
        "component": component,
        "cost_rows": cost_rows[["item", "detail"]].to_dict("records"),
        "lifetime_rows": lifetime_rows[["item", "detail"]].to_dict("records"),
        "repair_conditions": repair_conditions,
        "replacement_conditions": replacement_conditions,
    }

def survey_summary():
    df = pd.read_csv(SURVEY_PATH)
    brand_col = next((c for c in df.columns if "brand" in c.lower()), None)
    sustainable_col = next((c for c in df.columns if "more sustainable" in c.lower()), None)
    rows = []
    if brand_col:
        rows.append({"Measure": "Survey responses", "Value": len(df)})
        rows.append({"Measure": "Most common brand", "Value": df[brand_col].dropna().astype(str).str.strip().str.lower().mode().iloc[0] if not df[brand_col].dropna().empty else "Not verified"})
    if sustainable_col:
        rows.append({"Measure": "Sustainability question responses", "Value": df[sustainable_col].notna().sum()})
    return pd.DataFrame(rows)

def _prepare_vendor_csv(raw_path, vendor):
    raw = pd.read_csv(raw_path, engine="python", on_bad_lines="skip")
    raw = raw.rename(columns={
        "Section": "section",
        "Item": "item",
        "Detail/Response": "detail"
    })
    raw["vendor"] = vendor
    raw["normalized_item"] = raw["item"].fillna("").astype(str).str.strip().str.lower()
    return raw
