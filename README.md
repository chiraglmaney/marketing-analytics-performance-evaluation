# Marketing Analytics & Budget Optimization Dashboard

End-to-end marketing analytics pipeline, publication-grade visualization suite, and interactive Streamlit dashboard built on `Marketing Analytics.xlsx` (`6,500` cleaned records across `7` channels and `8` US states).

## Project Structure

```text
acharya_datathon/
├── app.py                                  # Interactive Streamlit + Plotly dashboard
├── analysis_charts.py                      # Executive evaluation & 300 DPI Matplotlib charts
├── marketing.py                            # Stage 1: Raw Excel cleaning, deduplication & KPI derivation
├── patch.py                                # Stage 2: Mixed-format Launch_Date normalization
├── column_cleanup.py                       # Stage 3: Redundant column removal & schema ordering
├── sanitize.py                             # Stage 4: Whitespace & null-cell verification
├── Marketing Analytics.xlsx                # Raw source workbook (Raw_Data sheet)
├── cleaned_marketing_data_production.csv   # Final sanitized dataset (6,500 rows x 34 cols)
├── chart1_channel_roas.png                 # ROAS benchmarking across 7 channels
├── chart2_state_revenue.png                # State-level gross revenue & ROAS breakdown
├── chart3_lead_funnel.png                  # 6-stage lead conversion funnel
├── chart4_budget_optimization.png          # 15%–25% budget reallocation simulation
├── Errors in datasets.docx                 # Data quality audit reference notes
└── requirements.txt                        # Python dependencies
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Launch the Interactive Dashboard

```bash
streamlit run app.py
```

The dashboard provides:
- **KPI Summary Cards** — Total Revenue, Total Ad Spend, Overall ROAS, Avg CPA, Conversions, and Avg CTR.
- **Channel Performance** — ROAS rankings, Spend vs. Revenue comparison, and full metrics table.
- **Geographic Revenue** — State-level revenue bars and Spend-vs-Revenue bubble plot.
- **Lead Funnel** — Conversion funnel and stage distribution across all 6 stages (`Cold Lead` to `Converted Customer` / `Churned Lead`).
- **Budget Optimizer** — Interactive sliders (`5%`–`40%` shift, channel vs. state split) simulating reallocation from lower-ROAS channels (`Google Ads`, `Tiktok Ads`) toward higher-ROAS channels (`Linkedin Ads`, `Youtube Ads`) and states (`California`, `Washington`).

### 3. Regenerate Executive Charts & Console Report

```bash
python analysis_charts.py
```

Generates the four 300 DPI PNG charts (`chart1_channel_roas.png` through `chart4_budget_optimization.png`) and prints the executive summary tables to stdout.

### 4. Re-run the Data Cleaning Pipeline (Optional)

Run the cleaning scripts in sequence if starting from `Marketing Analytics.xlsx`:

```bash
python marketing.py
python patch.py
python column_cleanup.py
python sanitize.py
```
