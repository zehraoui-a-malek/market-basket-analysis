# Market Basket Analysis for Product Bundling

Association-rule mining on retail transaction data to identify co-purchased products and recommend plausible product bundles.

## Problem Statement

Given a log of retail transactions, find sets of products that are frequently purchased together, and recommend bundles based on statistically meaningful co-occurrence — not just raw popularity.

This is an **unsupervised** task (frequent pattern / association rule mining), not classification or regression — there is no target label.

## Dataset

- **Source:** [Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail) — UCI Machine Learning Repository
- **Direct download:** [Online Retail.zip](https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip) (extract `Online Retail.xlsx`)
- **License/terms:** See the UCI dataset page linked above.
- **Description:** Invoice-level transactions from a UK-based online retailer, Dec 2010–Dec 2011. Each row is one product line item within an invoice (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`).

Place the downloaded file at `data/raw/Online Retail.xlsx` (not committed — see `.gitignore`).

## Methodology

1. **Cleaning** — removed cancelled invoices (`InvoiceNo` starting with `C`), non-positive quantities, and rows with missing `Description`.
   - Rows before cleaning: `541909`
   - Rows after cleaning: `530693`
2. **Basket construction** — grouped line items by `InvoiceNo`, collected distinct products per invoice, one-hot encoded with `mlxtend.preprocessing.TransactionEncoder`.
   - Invoices (baskets): `<N>`
   - Distinct products before/after any frequency filter: `<N>` → `<N>`
3. **Rule mining** — ran both **Apriori** and **FP-Growth** at `min_support = <value>`, then generated rules with `mlxtend.frequent_patterns.association_rules` at `min_confidence = <value>`.
   - Apriori runtime: `<seconds>`
   - FP-Growth runtime: `<seconds>`
4. **Filtering & ranking** — kept rules with `lift > <value>`, sorted by lift, selected top `<N>`.

## Why Lift, Not Just Confidence

Confidence(A→B) is inflated whenever B is simply a popular item — it looks high regardless of any real relationship with A. Lift corrects for this by comparing confidence against B's baseline popularity.

**Example from this dataset:**

| Rule | Support | Confidence | Lift | Interpretation |
|---|---|---|---|---|
| `<item A>` → `<popular item B>` | `<val>` | `<high val>` | `<≈1>` | High confidence, but lift ≈ 1 — B is just generally popular; not a real bundle signal |
| `<item C>` → `<item D>` | `<val>` | `<moderate val>` | `<high val>` | Moderate confidence but high lift — a genuine co-purchase pattern |

## Results — Top Rules

Full table: [`reports/top_rules.csv`](reports/top_rules.csv)

| Antecedent | Consequent | Support | Confidence | Lift |
|---|---|---|---|---|
| `<...>` | `<...>` | `<...>` | `<...>` | `<...>` |

**Interpretation:** `<2–3 sentences on which rules look like genuine bundling opportunities and which look like artifacts of popularity>`

## Limitations

- Co-purchase does not prove causal sales impact — a high-lift rule shows association, not that bundling the products would increase sales.
- The dataset is dominated by a small number of countries (mostly UK); rules may not generalize across regions. *(See optional country comparison below if performed.)*
- Non-product charge rows (e.g. postage) were `<excluded / handled how>`.
- `<any other caveat specific to your run — e.g. frequency filtering, threshold sensitivity>`

## Optional: Cross-Segment Stability *(if bonus completed)*

`<Comparison of rules across two countries or time periods, and which bundles remained stable>`

## Project Structure

```
market-basket-analysis/
├── data/raw/                  # Online Retail.xlsx (gitignored)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_rule_mining.ipynb
│   └── 03_interpretation.ipynb
├── src/
│   ├── cleaning.py
│   ├── baskets.py
│   ├── mining.py
│   └── reporting.py
├── reports/top_rules.csv
├── tests/test_cleaning.py
├── requirements.txt
└── README.md
```

## Setup & Reproduction

```bash
# 1. Clone the repo
git clone <repo-url>
cd market-basket-analysis

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download the dataset and place it at data/raw/Online Retail.xlsx
#    https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip

# 5. Run notebooks in order
jupyter notebook notebooks/01_eda.ipynb
```

## Requirements

```
pandas
mlxtend
openpyxl
matplotlib
```

## License

`<e.g. MIT — add a LICENSE file if appropriate>`