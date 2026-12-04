import pandas as pd
from pathlib import Path

CSV_PATH = Path(__file__).with_name("roofing_materials.csv")

ITEMS = [
    {"key": "ngao_tile_g24", "label": "Ngao Tiles G24 (0.50mm +/- 10%)", "unit": "pcs", "default_qty": 1050},
    {"key": "ngao_hips", "label": "Ngao Hips", "unit": "pcs", "default_qty": 50},
    {"key": "ngao_ridges", "label": "Ngao Ridges", "unit": "pcs", "default_qty": 5},
    {"key": "ngao_valleys", "label": "Ngao Valleys", "unit": "pcs", "default_qty": 21},
    {"key": "ngao_touch_up_kits", "label": "Ngao Touch Up Kits", "unit": "kits", "default_qty": 10},
    {"key": "ngao_serrated_nails", "label": "Ngao Serrated Roofing Nails", "unit": "kg", "default_qty": 50},
]

QUOTATION_REFERENCE_TOTAL = 925100.0


def load_prices(csv_path=CSV_PATH):
    df = pd.read_csv(csv_path)
    return df.set_index("material")["unit_price"].to_dict()


def quick_area_estimate(roof_area_m2):
    roof_area_m2 = float(roof_area_m2)
    if roof_area_m2 <= 0:
        raise ValueError("Roof area must be greater than zero")

    # Reference ratios are estimates until the application has separate roof take-off measurements.
    quantities = {
        "ngao_tile_g24": max(1, int(round(roof_area_m2 * 2))),
        "ngao_hips": max(1, int(round(roof_area_m2 * 0.1))),
        "ngao_ridges": max(1, int(round(roof_area_m2 * 0.1))),
        "ngao_valleys": max(1, int(round(roof_area_m2 * 0.05))),
        "ngao_touch_up_kits": max(1, int(round(roof_area_m2 / 50))),
        "ngao_serrated_nails": max(1, int(round(roof_area_m2 * 0.1))),
    }
    quote = calculate_itemized_quote(quantities)

    return {
        "roof_area_m2": round(roof_area_m2, 2),
        **quantities,
        "materials_cost": quote["total"],
        "total_cost": quote["total"],
    }


def calculate_itemized_quote(quantities):
    prices = load_prices()
    total = 0.0
    line_items = []

    for item in ITEMS:
        key = item["key"]
        qty = float(quantities.get(key, 0))
        unit_price = float(prices.get(key, 0))
        amount = qty * unit_price
        total += amount
        line_items.append({
            "label": item["label"],
            "key": key,
            "qty": qty,
            "unit": item["unit"],
            "unit_price": unit_price,
            "amount": amount,
        })

    return {
        "line_items": line_items,
        "total": round(total, 2),
    }


def read_quantity(item):
    try:
        value = input(f"Enter quantity for {item['label']} ({item['unit']}) [{item['default_qty']}]: ")
    except EOFError:
        return float(item["default_qty"])

    value = (value or str(item["default_qty"])).strip()
    quantity = float(value)
    if quantity < 0:
        raise ValueError("Quantity cannot be negative")
    return quantity


def get_user_quantities():
    return {item["key"]: read_quantity(item) for item in ITEMS}


if __name__ == "__main__":
    print("Ngao Roofing Quotation App")
    print("-" * 75)
    print("Rates are VAT-inclusive based on the supplied Ngao quotation.")
    print("Reference quotation total: KES 925,100.00")
    print("-" * 75)

    roof_area_m2 = float(input("Enter roof area in square metres (m²) [optional estimate only]: ") or "0")
    if roof_area_m2 > 0:
        quick_quote = quick_area_estimate(roof_area_m2)
        print("\nQuick area-based reference (not a roof take-off)")
        print("-" * 75)
        print(f"Area: {quick_quote['roof_area_m2']} m²")
        print(f"Estimated reference total: KES {quick_quote['total_cost']:,.2f}")

    print("\nPress Enter to use the supplied quotation quantities.")
    quantities = get_user_quantities()
    quote = calculate_itemized_quote(quantities)

    print("\nOffice-style quotation (VAT inclusive)")
    print("-" * 75)
    for item in quote["line_items"]:
        print(f"{item['label']:<36} Qty {item['qty']:>8.0f} @ KES {item['unit_price']:>8,.2f} = KES {item['amount']:>12,.2f}")

    print("-" * 75)
    print(f"{'TOTAL INCL. VAT':<36} KES {quote['total']:>12,.2f}")
