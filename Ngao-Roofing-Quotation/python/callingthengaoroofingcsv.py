import pandas as pd
from pathlib import Path

CSV_PATH = Path(__file__).with_name("roofing_materials.csv")


def load_prices():
    df = pd.read_csv(CSV_PATH)
    return df.set_index("material")["unit_price"].to_dict()


def manual_quotation():
    print("Harvey Home Depot / Ngao Roofing Manual Quotation")
    print("-" * 60)

    customer_name = input("Attending to: ").strip() or "Ann Njao"
    roof_area_m2 = float(input("Roof area in m²: ") or "0")
    tiles_needed = int(input("Ngao tiles G24 needed [1050]: ") or "1050")
    hips_needed = int(input("Ngao hips needed [50]: ") or "50")
    ridges_needed = int(input("Ngao ridges needed [5]: ") or "5")
    valleys_needed = int(input("Ngao valleys needed [21]: ") or "21")
    touch_up_kits = int(input("Ngao touch-up kits [10]: ") or "10")
    nails_kg = int(input("Serrated nails in kg [50]: ") or "50")

    prices = load_prices()
    total = (
        tiles_needed * prices["ngao_tile_g24"]
        + hips_needed * prices["ngao_hips"]
        + ridges_needed * prices["ngao_ridges"]
        + valleys_needed * prices["ngao_valleys"]
        + touch_up_kits * prices["ngao_touch_up_kits"]
        + nails_kg * prices["ngao_serrated_nails"]
    )

    print("\nManual quotation summary")
    print("-" * 60)
    print(f"Attending to: {customer_name}")
    print(f"Roof area: {roof_area_m2} m²")
    print(f"TOTAL INCL. VAT: KES {total:,.2f}")


if __name__ == "__main__":
    manual_quotation()
