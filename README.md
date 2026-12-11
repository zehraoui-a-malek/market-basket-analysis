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

The run documented below used `data/raw/retaildf.xlsx`, which is the same UCI Online Retail extract (sheet `Online Retail`, 541,909 rows). The file is not committed. `src/config.py` auto-detects either `data/raw/Online Retail.xlsx` or `data/raw/retaildf.xlsx`, and also accepts an `MBA_DATASET` environment variable.

## Methodology

1. **Cleaning** — removed cancelled invoices (`InvoiceNo` starting with `C`), non-positive quantities, rows with missing/blank `Description`, and non-product StockCodes (postage, fees, manual adjustments, samples, vouchers).
   - Rows before cleaning: `541,909`
   - Rows after cleaning: `528,335` (`13,574` rows removed)
   - Invoices before cleaning: `25,900` → after cleaning: `19,954`
   - Distinct products before cleaning: `4,070` → after cleaning: `3,910`
2. **Basket construction** — grouped line items by `InvoiceNo`, collected distinct products per invoice, then kept only products appearing in **more than 10 distinct invoices** (distinct-invoice count, not raw row count). One-hot encoded with `mlxtend.preprocessing.TransactionEncoder`.
   - Distinct products before frequency filter: `3,910` → after: `3,130`
   - Invoices (baskets) before frequency filter: `19,954` → after: `19,914`
   - Encoded basket matrix: `19,914 rows × 3,130 columns`
3. **Rule mining** — ran both **Apriori** and **FP-Growth** at `min_support = 0.02`, then generated rules with `mlxtend.frequent_patterns.association_rules` at `min_confidence = 0.3`.
   - Apriori: `385` frequent itemsets, `165` rules, runtime `0.67s` (final notebook run)
   - FP-Growth: `385` frequent itemsets, `165` rules, runtime `1.05s` (final notebook run)
   - The itemsets and rules produced by the two algorithms were identical. Runtime ordering was **not stable** across repeated runs: an earlier identical run took `2.40s` for Apriori and `0.96s` for FP-Growth. At this dataset size and support threshold, system load dominates the difference, so neither algorithm is reliably faster here.
4. **Filtering & ranking** — kept rules with `confidence ≥ 0.3` and `lift ≥ 5.0`, sorted by lift, and saved the top `15` rules.

## Why Lift, Not Just Confidence

Confidence(A→B) is inflated whenever B is simply a popular item — it can look high even when A tells you little about B. Lift corrects for this by comparing confidence against B's baseline popularity:

```
lift(A→B) = confidence(A→B) / support(B)
```

**Important finding for this dataset:** the literal query
`rules[(rules['confidence'] > 0.5) & (rules['lift'] < 1.3)]` returns **0 rules**. The most frequent product, `85123A` (WHITE HANGING HEART T-LIGHT HOLDER), appears in only `11.06%` of baskets. Therefore any rule with a single-item consequent and confidence above `0.5` must have lift above roughly `0.5 / 0.1106 ≈ 4.52`; a high-confidence/low-lift popularity artifact simply cannot occur here at these thresholds. I am reporting that result rather than inventing an example.

The closest real high-confidence rule with the *lowest* lift is still far above 1, while the highest-lift rules are genuine bundle candidates:

| Rule | Support | Confidence | Lift | Interpretation |
|---|---|---|---|---|
| `22697` (GREEN REGENCY TEACUP AND SAUCER) → `22423` (REGENCY CAKESTAND 3 TIER) | `0.025560` | `0.501478` | `5.020829` | Lowest lift among rules with confidence > 0.5, but lift is still ~5.0 — not a lift≈1 popularity artifact |
| `22697` + `22699` (GREEN + ROSES REGENCY TEACUP AND SAUCER) → `22698` (PINK REGENCY TEACUP AND SAUCER) | `0.027217` | `0.705729` | `18.347116` | Genuine bundle signal: buying two colourways strongly predicts the third |

## Results — Top Rules

Full table: [`reports/top_rules.csv`](reports/top_rules.csv)

Filtering: `confidence ≥ 0.3`, `lift ≥ 5.0`. `157` rules passed the filter; the top `15` by lift are shown below. The CSV keeps full precision; values here are rounded to 6 decimal places.

| Antecedents | Consequents | Support | Confidence | Lift |
|---|---|---|---|---|
| 22697, 22699 | 22698 | 0.027217 | 0.705729 | 18.347116 |
| 22698 | 22697, 22699 | 0.027217 | 0.707572 | 18.347116 |
| 22697 | 22698, 22699 | 0.027217 | 0.533990 | 17.752721 |
| 22698, 22699 | 22697 | 0.027217 | 0.904841 | 17.752721 |
| 22697 | 22698 | 0.031787 | 0.623645 | 16.213150 |
| 22698 | 22697 | 0.031787 | 0.826371 | 16.213150 |
| 22697, 22698 | 22699 | 0.027217 | 0.856240 | 15.995465 |
| 22699 | 22697, 22698 | 0.027217 | 0.508443 | 15.995465 |
| 23300 | 23301 | 0.027418 | 0.720317 | 15.711265 |
| 23301 | 23300 | 0.027418 | 0.598028 | 15.711265 |
| 22697 | 22423, 22699 | 0.020488 | 0.401970 | 15.247313 |
| 22423, 22699 | 22697 | 0.020488 | 0.777143 | 15.247313 |
| 22699 | 22423, 22697 | 0.020488 | 0.382739 | 14.974202 |
| 22423, 22697 | 22699 | 0.020488 | 0.801572 | 14.974202 |
| 22699 | 22698 | 0.030079 | 0.561914 | 14.608289 |

**Interpretation:** the table is dominated by permutations of the same Regency teacup trio (green/pink/roses) plus the Regency cakestand, and by the two Gardeners Kneeling Pad designs. These look like genuine bundle opportunities: the lift values are high and the item sets are stylistically related. The many reciprocal rows are directional restatements of the same association, not separate opportunities. A ranking that de-duplicates by item set would surface roughly three product stories: the three-colour teacup set, the teacup + cakestand afternoon-tea set, and the two kneeling-pad designs.

## Limitations

- **Co-purchase does not prove causal sales impact.** A high-lift rule shows association, not that bundling the products would increase sales. A controlled test is needed before claiming commercial uplift.
- The dataset is dominated by the United Kingdom; rules may not generalize across regions.
- Non-product charge rows were removed by explicit StockCode (`POST`, `DOT`, `D`, `M`/`m`, `BANK CHARGES`, `C2`, `CRUK`, `PADS`, `AMAZONFEE`, `B`, `S`, gift vouchers). `ADJUST` is handled in code but does not occur in this extract.
- Results are sensitive to the support/frequency thresholds. At `min_support = 0.02`, only 165 rules are produced; lowering support yields many more rules (and more compute/memory).
- Directional duplicates are retained in the CSV. A production bundle list should de-duplicate by undirected item set.

## Optional: Cross-Segment Stability

Not performed in this run. The report focuses on the full cleaned transaction set only.

## Project Structure

```
market-basket-analysis/
├── data/raw/                  # retaildf.xlsx / Online Retail.xlsx (gitignored)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_rule_mining.ipynb
│   └── 03_interpretation.ipynb
├── src/
│   ├── config.py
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
git clone https://github.com/zehraoui-a-malek/market-basket-analysis.git
cd market-basket-analysis

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download the dataset and place it at data/raw/Online Retail.xlsx
#    (data/raw/retaildf.xlsx is also detected automatically)
#    https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip

# 5. Run the notebooks in order
jupyter notebook notebooks/01_eda.ipynb

# Or run the cleaning tests
pytest -q
```

## Requirements

See [`requirements.txt`](requirements.txt): pandas, numpy, scikit-learn, matplotlib, seaborn, joblib, jupyter, pytest, mlxtend, openpyxl.

## License

No license file is included in this repository. Add one if you intend to distribute the code.
