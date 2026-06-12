# E-Commerce Arbitrage Scouter

A lightweight, generalized pipeline for evaluating e-commerce arbitrage opportunities. This tool processes raw pricing and fee data, applies customizable gating and validation rules, and categorizes products based on true Return on Investment (ROI).

## Architecture

- **`rules.py`**: A validation engine that checks products against customizable thresholds (e.g., restricted categories, minimum ROI, platform dominance).
- **`analyze_roi.py`**: Post-processes ranked data to identify false positives. It uses heuristics like the `price_cost_ratio` to flag listings that have artificially high ROIs due to pack-size mismatches or inactive/parked sellers.
- **`pipeline.py`**: An example orchestrator demonstrating how to string the rules engine and ROI analyzer together in a data pipeline.

## Usage

1. **Evaluate Data Stream:**
   Run your raw data through the pipeline orchestrator to filter out invalid items.
   ```bash
   python src/pipeline.py
   ```

2. **Analyze ROI:**
   Run the ROI analyzer on your filtered data to separate plausible leads from suspect data anomalies.
   ```bash
   python src/analyze_roi.py --input data.csv --plausible safe.csv --suspects review.csv --ratio 15.0
   ```

## Design Philosophy

This tool is designed to be highly modular. By abstracting the core logic into specific scripts, it can easily be integrated into larger, asynchronous data-scraping workflows or serverless architectures.
