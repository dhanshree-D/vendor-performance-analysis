# Vendor Performance & Profitability Analysis
An End-to-End data analytics project that uses **SQL Server,Python and PowerBI** to evaluate vendor performance, brand profitability and inventory efficiency for retail/wholesale business.

---------

## Table of Contents
- [Overview](#overview)
- [Business Problem](#buisness-problem)
- [Objectives](#objectives)
- [Dataset](#dataset)
- [Tech Stack](#techstack)
- [Project workflow](#project-workflow)
- [KPIs](#kpis)
- [Dashboard](#dashboard)
- [Key Findings](#key-findings)
- [Project Structure](#project-structure)
- [How to Run ](#how-to-run)
- [Recommendations](#recommendations)
- [Future WorK & Limitations](#limitations--future-work)

---

## Overview

This project analyses a year of vendor, purchase, sales and inventory data for liquor and wine retail business to understand which vendors and brands drive profit and where money is being lost.

## Buisness problem 

Effective inventory and sales management are critical in the retail sector. Poor pricing, slow-moving stock and heavy relaiance on a few vendors can reduce profitability.
## Objectives
- Identify inderperforming brands that need pricing or promotionaml adjustments
- Determine vendor contributions to sales and profit
- Analyse the cost-benefit of bulk purchasing
- Investigate inventory turnover inefficiencies
- Statistically validate differences in vendor profitability

## Dataset

Retail inventory data for 2024, loaded from six csv Files into a SQL Server Database(`Inventory`):

| Table  | Records  | Description |
|---|---|---|
|`sales` | 12,825,363 | Store-level sales Transactions|
|`Purchase`| 2,372,474 | Purchase orders received from vendors|
|`begin_inventory` | 206,529 | Stock on hand at the start of the year |
|`end_inventory `|  224,489 | Stock on hand at the end pf the year|
|`purchase_prices` | 12,261 | Brand-level purchase and retail prices|
|`vendor_invoice  `| 5,543 | Vednor invoices, including freight cost |

## Techstack

| Area | Tools|
|---|---|
| Database | Mircosoft SQL Server(SQL Express),SQL(CTEs,joins,aggregations)
| Data Processing | Python:pandas, NumPy, SQLAlchemy, pydoc, logging|
| Analysis & Statistics| Matplotlib, Seaborn, Scipy|
| Visualization | PowerBI |
| Notebooks | Jupyter |


## Project Workflow

```
Raw CSV files
     │  Ingestion_db.py  (loads each CSV into SQL Server, with logging)
     ▼
SQL Server database (6 tables)
     │  SQL exploration (Exploratory_Data_Analysis.ipynb)
     ▼
Vendor summary table  ← get_vendor_summary.py (CTEs + KPI calculation)
     │
     ▼
EDA, cleaning, hypothesis testing (Vendor_Performance_Analysis.ipynb)
     │
     ▼
Power BI dashboard → business insights & recommendations
```

1. **Ingestion**: `Ingestion_db.py` reads every CSV and writes it to its own SQL Server table, logging progress and total time (the full load took roughly 26 to 39 minutes because of the 12.8M-row sales table).
2. **SQL exploration**: Checked record counts and table structure, then studied one vendor across `purchases`, `purchase_prices`, `vendor_invoice` and `sales` to understand how the tables relate.
3. **Vendor summary table**: `get_vendor_summary.py` uses three CTEs (`FreightSummary`, `PurchaseSummary`, `SalesSummary`) and joins them into one table of **10,692 vendor-brand records**, so the 12.8M sales rows don't need to be re-queried for every analysis.
4. **Cleaning**: Converted `Volume` to numeric, filled missing sales values with 0 (178 brands were purchased but had no sales), stripped whitespace from vendor names and descriptions, and handled infinite values from divisions by zero.
5. **Calculated KPIS**: Calculated gross profit, profit margin, stock turnover and sales-to-purchase ratio.
6. **EDA**: Distributions, box plots, correlation heatmap and outlier checks. For the analysis, records with zero or negative gross profit, profit margin or sales quantity were filtered out, leaving **8,565 records**.
7. **Hypothesis testing**: Confidence intervals and a Welch's two-sample t-test on profit margins.
8. **Dashboard**: Power BI report built on the cleaned vendor summary.

## KPIs

Calculated in `get_vendor_summary.py`:

| KPI | Formula |
|---|---|
| Gross Profit | `TotalSalesDollars − TotalPurchaseDollars` |
| Profit Margin (%) | `Gross Profit / TotalSalesDollars × 100` |
| Stock Turnover | `TotalSalesQuantity / TotalPurchaseQuantity` |
| Sales-to-Purchase Ratio | `TotalSalesDollars / TotalPurchaseDollars` |
| Unsold Inventory Value | `(TotalPurchaseQuantity − TotalSalesQuantity) × PurchasePrice` |

## Dashboard
<img width="1372" height="790" alt="dashboard" src="https://github.com/user-attachments/assets/ae4893b0-83ae-4f84-a976-1aa1f5e24dac" />


## Key Findings

**Headline numbers (from the dashboard)**

| Total Sales | Total Purchase | Gross Profit | Unsold Capital |
|---|---|---|---|
| $441.41M | $307.34M | $134.07M | $2.71M |

**Top performers**
- **Diageo North America** is the largest vendor by sales (about $68M), followed by Martignetti Companies ($39M) and Pernod Ricard USA ($32M).
- The top brands are **Jack Daniel's No 7 Black ($7.96M)**, **Tito's Handmade Vodka ($7.40M)** and **Grey Goose Vodka ($7.21M)**.

**Vendor dependency**
- The **top 10 vendors account for about 65.7% of total purchases**, so purchasing is highly concentrated. Diageo alone accounts for about 16.3%.

**Bulk purchasing**
- Larger orders get much cheaper unit prices: the average unit price is about **$39.06 for small orders, $15.49 for medium orders and $10.78 for large orders**. That is roughly **72% lower for large orders than small ones**.

**Slow-moving inventory**
- About **$2.71M of capital is tied up in unsold inventory**. The vendors with the most unsold stock are Diageo (about $722K), Jim Beam ($555K), Pernod Ricard ($471K) and William Grant & Sons ($402K).
- The lowest stock turnover (below 1, meaning more was bought than sold) is seen with **Alisa Carr Beverages (0.62), Highland Wine Merchants (0.71), Park Street Imports (0.75), Circa Wines (0.76) and Dunn Wine Brokers (0.77)**.

**Brands to review for promotion or pricing**
- **198 brands** have low sales (at or below the 15th percentile, about $560) but high profit margins (at or above the 85th percentile, about 65%). These are good candidates for promotions, better placement or pricing changes, since they earn well per unit but sell little.

**Hypothesis test: do high-sales and low-sales vendors earn different margins?**

| Group | Mean Profit Margin | 95% Confidence Interval |
|---|---|---|
| Top vendors (top 25% by sales) | 31.17% | 30.74% to 31.61% |
| Low vendors (bottom 25% by sales) | 41.55% | 40.48% to 42.62% |



## Recommendations

1. **Reduce vendor dependency.** Spend purchases across more vendors, so that a few supplier don't control about two-thirds of spend.
2. **Use bulk purchasing where demand supports it**, since large orders cut the unit cost substantially.
3. **Cut or renegotiate with slow-moving vendors** that have turnover well below 1, and review order quantities to free up the $2.71M of unsold capital.
4. **Promote or reprice the high-margin, low-sales brands** to grow their volume.
5. **Protect the top vendors and brands**, because they drive the bulk of revenue.

## Project Structure

```
vendor-performance-analysis/
│
├── data/
│   ├── CSV Files                           # Raw CSV files
│
├── logs/                              # Script logs
│   ├── Ingestion_db.log
│   └── get_vendor_summary.log
│
├── Notebooks/                          # Jupyter Notebook
│  ├──Exploratory_Data_Analysis.ipynb    
│  ├── Vendor_Performance_Analysis.ipynb   
│
├── dashboard/                           # PowerBI Dasboard
│  └──Vendor Performance Dashboard.pbix 
├── README.md
└── .gitignore

```

## How to Run

**Requirements:** Python 3.9+, SQL Server (or SQL Express), ODBC Driver 17 for SQL Server, Power BI Desktop.

```bash
pip install pandas numpy sqlalchemy pyodbc matplotlib seaborn scipy jupyter
```

1. Create a database named `Inventory` in SQL Server.
2. Place the CSV files in a data folder and update the folder path and the server name in `Ingestion_db.py`.
3. Create a `logs/` folder, then load the data:
   ```bash
   python Ingestion_db.py
   ```
4. Build the vendor summary table:
   ```bash
   python get_vendor_summary.py
   ```
5. Open the notebooks and run them in order:
   - `Exploratory_Data_Analysis.ipynb`
   - `Vendor_Performance_Analysis.ipynb`
6. Open the `.pbix` file in Power BI Desktop and point it at the `vendor_sales_summary` table.

## Limitations & Future Work

- Analysis covers a single year (2024), so seasonality and trends over time are not captured.
- Gross profit here uses purchase cost only; freight, excise tax and operating costs are not deducted.
- Possible next steps: add time-series analysis, vendor delivery and lead-time metrics, and automate the pipeline with scheduled refreshes.

---
## Author and contact 
**Dhanshree Patil**

📧[<ins>Email</ins>] : <ins>dhashreepatil0211@gmail.com</ins>

🔗 [<ins>LinkedIn</ins>](https://www.linkedin.com/in/dhanshree-patil-30294131b/)
