import pandas as pd
from pathlib import Path

CSV_PATH = Path(__file__).with_name("roofing_materials.csv")

ITEMS = [
    ("ngao_tile_g24", "Ngao Tiles G24 (0.50mm +/- 10%)", "pcs", 1050),
    ("ngao_hips", "Ngao Hips", "pcs", 50),
    ("ngao_ridges", "Ngao Ridges", "pcs", 5),
    ("ngao_valleys", "Ngao Valleys", "pcs", 21),
    ("ngao_touch_up_kits", "Ngao Touch Up Kits", "kits", 10),
    ("ngao_serrated_nails", "Ngao Serrated Roofing Nails", "kg", 50),
]


def load_prices(csv_path=CSV_PATH):
    df = pd.read_csv(csv_path)
    return df.set_index("material")["unit_price"].to_dict()


def itemized_quote():
    prices = load_prices()
    print("Harvey Home Depot / Ngao Roofing Itemized Quotation")
    print("-" * 75)

    line_items = []
    total = 0.0

    for key, label, unit, default_qty in ITEMS:
        raw_qty = input(f"Enter quantity for {label} ({unit}) [{default_qty}]: ").strip()
        qty = float(raw_qty or default_qty)
        if qty < 0:
            raise ValueError("Quantity cannot be negative")
        unit_price = float(prices[key])
        amount = qty * unit_price
        line_items.append((label, unit, qty, unit_price, amount))
        total += amount

    print("\nQuotation breakdown (VAT inclusive)")
    print("-" * 75)
    for label, unit, qty, unit_price, amount in line_items:
        print(f"{label:<36} Qty: {qty:>8.0f} {unit:<4} @ KES {unit_price:,.2f} = KES {amount:,.2f}")

    print("-" * 75)
    print(f"{'TOTAL INCL. VAT':<36} KES {total:,.2f}")


if __name__ == "__main__":
    itemized_quote()
