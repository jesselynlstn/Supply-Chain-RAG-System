import os
import json
from datetime import datetime

RAW_DIR = "data/raw"
OUTPUT_FILE = "data/processed/components_cleaned.json"

def flatten_specs(specs_list):
    return {
        spec["attribute"]["name"]: spec["displayValue"]
        for spec in specs_list if "attribute" in spec and "displayValue" in spec
    }

def extract_sellers(sellers_list):
    simplified_sellers = []
    for seller in sellers_list:
        offers = seller.get("offers", [])
        for offer in offers:
            simplified_sellers.append({
                "company": seller.get("company", {}).get("name"),
                "is_authorized": seller.get("isAuthorized"),
                "inventory_level": offer.get("inventoryLevel"),
                "moq": offer.get("moq"),
                "prices": offer.get("prices", [])
            })
    return simplified_sellers

def clean_nexar_file(filename, category):
    path = os.path.join(RAW_DIR, filename)
    with open(path) as f:
        raw = json.load(f)

    results = raw.get("data", {}).get("supSearch", {}).get("results", [])
    cleaned = []

    for r in results:
        part = r.get("part", {})
        cleaned.append({
            "category": category,
            "mpn": part.get("mpn"),
            "description": part.get("shortDescription"),
            "manufacturer": part.get("manufacturer", {}).get("name"),
            "specs": flatten_specs(part.get("specs", [])),
            "sellers": extract_sellers(part.get("sellers", [])),
            "source_file": filename,
            "scrape_date": datetime.today().isoformat()
        })

    return cleaned

if __name__ == "__main__":
    files = [
        ("microcontroller.json", "microcontroller"),
        ("capacitor.json", "capacitor"),
        ("memory_chip.json", "memory chip")
    ]

    os.makedirs("data/processed", exist_ok=True)

    all_cleaned = []
    for fname, category in files:
        all_cleaned.extend(clean_nexar_file(fname, category))

    with open(OUTPUT_FILE, "w") as f:
        json.dump(all_cleaned, f, indent=2)

    print(f"Cleaned data saved to {OUTPUT_FILE} with {len(all_cleaned)} entries")
