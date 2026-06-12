"""
E-Commerce ROI Analyzer

Post-processes ranked pricing data into decision-ready buckets and flags false positives.
A high ROI on a tiny unit cost is usually a trap:
  - pack-size mismatch (our cost = 1 supplier unit; the marketplace listing is a case/multipack)
  - a dead listing (one seller parked high, no real sales)

Heuristic: Buy Box / unit cost > max_ratio => SUSPECT, route to manual review.
"""
import argparse
import csv

def safe_float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

def analyze_roi(input_csv: str, output_plausible: str, output_suspects: str, max_ratio: float = 15.0):
    with open(input_csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    prof = [r for r in rows if (safe_float(r.get("net_profit")) or 0) > 0]

    plausible, suspect = [], []
    for r in prof:
        cost = safe_float(r.get("cost"))
        bb = safe_float(r.get("buybox_price"))
        ratio = (bb / cost) if (cost and bb) else 0
        r["price_cost_ratio"] = round(ratio, 1)
        
        if ratio > max_ratio:
            suspect.append(r)
        else:
            plausible.append(r)

    # Sort plausible by sales rank (best demand first)
    plausible.sort(key=lambda r: (safe_float(r.get("sales_rank")) is None, safe_float(r.get("sales_rank")) or float('inf')))
    # Sort suspects by ROI%
    suspect.sort(key=lambda r: safe_float(r.get("roi_pct")) or 0, reverse=True)

    fields = list(rows[0].keys()) + ["price_cost_ratio"] if rows else []
    
    for name, data in ((output_plausible, plausible), (output_suspects, suspect)):
        with open(name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(data)

    print(f"Total evaluated: {len(rows)}")
    print(f"Profitable:      {len(prof)}")
    print(f"  PLAUSIBLE:     {len(plausible)} -> {output_plausible}")
    print(f"  SUSPECT:       {len(suspect)} -> {output_suspects} (verify pack size / liveness by hand)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input CSV file with cost and buybox data")
    parser.add_argument("--plausible", default="roi_plausible.csv", help="Output file for plausible ROIs")
    parser.add_argument("--suspects", default="roi_suspects.csv", help="Output file for suspect ROIs")
    parser.add_argument("--ratio", type=float, default=15.0, help="Buy Box / cost ratio threshold")
    args = parser.parse_args()

    analyze_roi(args.input, args.plausible, args.suspects, args.ratio)
