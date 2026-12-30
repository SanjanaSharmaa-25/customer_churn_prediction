# Customer Churn & Retention Intelligence

An end-to-end analytics project that finds which customers of an online retailer are likely to stop buying, and estimates how much revenue is at risk. It covers data cleaning (Python), business analysis (SQL), churn prediction (Scikit-learn) and an interactive two-page Power BI dashboard.

## Business problem

Winning a new customer costs far more than keeping an existing one, but the company does not know which customers are about to leave or where to spend a limited retention budget. This project answers three questions:

1. How healthy is the business (revenue, orders, repeat customers)?
2. Which customers matter most for revenue?
3. Which customers are likely to churn, and how much revenue is exposed?

## Dataset

UCI Online Retail II: transactions of a UK-based online retailer, December 2009 to December 2011.

| Stage | Rows |
|---|---|
| Raw transactions (both sheets combined) | 1,067,371 |
| After cleaning | 1,033,030 |
| Order lines with a known customer (loaded to MySQL) | 797,885 |
| Identified customers | 5,942 |

About 22.8% of rows have no Customer ID. They cannot be tracked per customer, so they are excluded from customer-level analysis.

## Approach

| Step | What was done | Tools |
|---|---|---|
| 1. Clean and validate | Removed 34,335 duplicate rows and 6 bad-debt rows, flagged cancellations and non-product lines (postage, fees), checked anomalies such as negative prices and extreme quantities | Python, Pandas, NumPy |
| 2. Store and query | Normalised MySQL schema with `customers`, `products` and `orders` tables, indexes for faster queries | MySQL |
| 3. Business analysis | Revenue, order, repeat-rate, Pareto (customer value) and country KPIs using joins, CTEs and window functions | SQL |
| 4. Define churn | A customer is churned if they make no valid purchase in the 90 days after a snapshot date. Features are built only from data before the snapshot, which avoids data leakage | Python |
| 5. Predict | Logistic Regression (baseline) and Random Forest, scored out-of-fold so no customer is scored by a model that saw them | Scikit-learn |
| 6. Prioritise | Risk tiers (High, Medium, Low) and estimated revenue at risk per customer | Python |
| 7. Report | Two-page interactive dashboard with a year slicer | Power BI, DAX |

Features used (6): recency, frequency, monetary value, tenure, average order value, cancellation rate.

## Key findings

- Valid product sales total about **£17.07M** from **5,852** purchasing customers and **36,612** orders. Average order value is about **£466**.
- **72.4%** of customers placed more than one order.
- Revenue is highly concentrated: the **top 20% of customers generate 77.2% of revenue**, and the top 40% generate 90.1%.
- **56.4%** of the 5,256 scored customers churned in the 90-day window.
- **Recency** is the feature most associated with churn (importance 0.376), followed by monetary value (0.236) and frequency (0.176).
- **1,459** customers fall in the High-risk tier, with about **£2.96M** of estimated revenue at risk.

## Model results

Evaluated on a 25% hold-out set of 1,314 customers.

| Model | ROC-AUC | PR-AUC | Top-10% precision |
|---|---|---|---|
| Logistic Regression | 0.787 | 0.808 | 0.885 |
| Random Forest | 0.793 | 0.812 | 0.885 |

The 10% of customers ranked most at risk were 88.5% actual churners, compared with a 56.4% churn rate overall. The two models perform almost the same, so the simpler Logistic Regression is a reasonable choice when explainability matters most.

## Dashboard

**Page 1: Business Overview**
KPI cards (revenue, customers, orders, average order value, repeat rate), monthly revenue trend, revenue concentration (Pareto), top countries, active customers per month and a year slicer.

![Business Overview](images/page1_business_overview.png)

**Page 2: Churn Risk**
Customers by risk tier, features associated with churn, model comparison and the top 10 customers by estimated revenue at risk, with a risk-tier slicer.

![Churn Risk](images/page2_churn_risk.png)

The Power BI file is in `powerbi/churn_dashboard.pbix`. Download it and open it with Power BI Desktop.

## Tech stack

Python (Pandas, NumPy, Scikit-learn), MySQL, SQL, Power BI (DAX), Git and GitHub.

## How to reproduce

1. Download the Online Retail II dataset and place the Excel file in `data/raw/`.
2. Create a virtual environment and install the packages used (`pandas`, `numpy`, `scikit-learn`, `sqlalchemy`, `pymysql`, `python-dotenv`, `openpyxl`).
3. Create a `.env` file in the project root with `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` and `DB_NAME`. Never commit this file.
4. Run the pipeline from the project root:

```bash
python src/convert_raw.py       # combine the two Excel sheets into one CSV
python src/data_quality.py      # clean and validate
# run the schema script (01_create_schema.sql) in MySQL, then:
python src/load_to_db.py        # load customers, products, orders
python src/build_features.py    # churn label and features
python src/train_model.py       # models, risk tiers, revenue at risk
```

## Limitations

- One random train-test split; there is no time-based validation yet.
- The 90-day window and the risk-tier thresholds (0.4 and 0.7) are business choices, not facts.
- Customers whose first purchase came after the snapshot date are not scored.
- Random Forest probabilities are not calibrated and revenue at risk uses past spend, so it is an estimate for prioritising, not an exact forecast.
- The dataset mixes retail and wholesale-style buyers, which raises average order value.
- Feature importance shows association, not cause.

## Next steps

Time-based validation, probability calibration, SHAP explanations, more features (order gaps, product mix) and an A/B test of a retention campaign.

## Author

**Sanjana Sharma**, BCA (AI & Data Science), Graphic Era Hill University
LinkedIn: linkedin.com/in/sanjanasharma25 | GitHub: github.com/sanjanasharmaa09-commits
