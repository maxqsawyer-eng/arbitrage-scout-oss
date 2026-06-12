"""
Scouter Pipeline Orchestrator

Mock pipeline demonstrating how rules.py and analyze_roi.py would be orchestrated
in a full data-processing workflow.
"""
import csv
import json
from rules import evaluate_listing

CONFIG = {
    "restricted_categories": ["Hazmat", "Restricted Brands"],
    "min_profit": 3.00,
    "min_roi": 0.25,
    "max_first_party_share": 0.7
}

def process_data_stream(input_csv: str, output_csv: str):
    """Read un-filtered data, apply rules, and output valid items for ROI analysis."""
    with open(input_csv, encoding="utf-8") as fin, open(output_csv, "w", newline="", encoding="utf-8") as fout:
        reader = csv.DictReader(fin)
        writer = csv.DictWriter(fout, fieldnames=reader.fieldnames + ["rejection_reasons"])
        writer.writeheader()
        
        for row in reader:
            # Type cast strings to floats for evaluation
            try:
                eval_row = {
                    "category": row.get("category"),
                    "net_profit": float(row.get("net_profit", 0)),
                    "roi_pct": float(row.get("roi_pct", 0)),
                    "is_first_party_seller": row.get("is_first_party_seller", "False").lower() == "true",
                    "first_party_share_pct": float(row.get("first_party_share_pct", 0))
                }
            except ValueError:
                continue

            result = evaluate_listing(eval_row, CONFIG)
            
            if result["is_approved"]:
                row["rejection_reasons"] = ""
                writer.writerow(row)
            else:
                row["rejection_reasons"] = json.dumps(result["rejection_reasons"])
                # We could log rejected items to a separate file, but we'll skip for this example
                pass
                
    print(f"Pipeline processing complete. Clean data written to {output_csv}")

if __name__ == "__main__":
    print("Run this orchestrator via imported functions in a real environment.")
