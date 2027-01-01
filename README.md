# Blinkit – Quick-Commerce Delivery SLA Diagnostic

**Submitted by:** Kush Agarwal  
**Enrollment Number:** we_da_en_ii_2608362  
**Batch:** WE-DA-EN-II-2608

---

## Project Overview

This project investigates where 10-minute delivery SLA misses occur in Mumbai and Bengaluru.

The analysis uses synthetic order data covering **2 November to 29 November 2026**. It examines delivery performance across cities, day-parts, dark-store clusters and product categories to identify the main operational bottlenecks.

The project also includes data cleaning, SQL analysis, statistical evidence checks, a reusable Python pipeline, a dashboard specification and an operations decision memo.

## How to Run the Project

Run the following commands using Python 3.9 or later from the repository root.

```bash
pip install pandas numpy

python make_data.py
python clean.py
python pipeline.py
python analysis.py
```

The `analysis.py` script runs every SQL file in the `sql/` directory using an in-memory SQLite database and then performs the pandas analysis.

The dashboard specification for C1 to C3 is available in `dashboard_spec.md`.

---

# Part A – Clean Data and Establish the Baseline

## A1. Data Cleaning

### Data Reconciliation

| Item | Rows |
|---|---:|
| Raw rows | 20,702 |
| Exact duplicates removed | 240 |
| Test records removed | 30 |
| **Clean rows** | **20,432** |
| Cancelled orders | 660 |
| Delivered orders | 19,772 |

All counts match the checkpoints in the project brief.

### City Name Standardisation

**Before cleaning:**
- Bangalore
- Bengaluru
- Mumbai
- Mumbai (with trailing space)
- bengaluru
- mumbai
- test

**After cleaning:**
- Bengaluru
- Mumbai

### Why Each Cleaning Step Matters

| Cleaning Step | What Would Go Wrong If Skipped? |
|---|---|
| Remove exact duplicate rows | 240 orders would be counted twice, increasing order counts and late deliveries. |
| Remove test records | 30 fake 1.0-minute deliveries would incorrectly improve SLA compliance. |
| Standardise city names using `dark_stores.csv` | City spellings would be split into multiple categories, making city-level analysis inaccurate. |
| Bring in cluster information | Cluster-level rankings in B2 would not be possible because the raw file does not contain a cluster column. |

## A2. KPI Definition – SLA Compliance

| Field | Definition |
|---|---|
| KPI Name | SLA Compliance |
| Definition | Percentage of delivered orders reaching customers within 10 minutes. |
| Question Answered | Are we keeping the 10-minute delivery promise? |
| Formula | (Delivered orders with delivery_minutes <= 10 / Total delivered orders) × 100 |
| Counted On | Delivered orders after removing duplicates and test records. Cancelled orders are excluded. |
| Segmentation | City, cluster, week, day-part and category |
| Target | 90% in every city |
| Starting Point | 84.26% |
| Period | 2–29 November 2026 |
| Owner | Regional Operations Director |
| Source | `orders_clean.csv` |

### Why `<= 10` Matters

| Rule | On-Time Orders | Compliance |
|---|---:|---:|
| <= 10 minutes | 16,659 | 84.26% |
| < 10 minutes | 16,486 | 83.38% |

A total of **173 delivered orders took exactly 10.0 minutes**.

The published calculation uses `<= 10` because the project brief defines an on-time delivery as one completed in 10 minutes or less.

Using `< 10` would incorrectly classify those 173 orders as late.

## A3. Baseline Analysis Using SQL

SQL files:
- `sql/01_overall_compliance.sql`
- `sql/02_compliance_by_city.sql`
- `sql/03_compliance_by_week.sql`

### Overall SLA Performance

| Delivered Orders | Late Orders | Compliance |
|---:|---:|---:|
| 19,772 | 3,113 | **84.26%** |

### City-Wise SLA Performance

| City | Delivered Orders | Late Orders | Compliance |
|---|---:|---:|---:|
| Bengaluru | 9,825 | 1,482 | 84.92% |
| Mumbai | 9,947 | 1,631 | 83.60% |

Both cities are below the 90% target.

### Weekly SLA Performance

| Week | Delivered Orders | Late Orders | Compliance |
|---|---:|---:|---:|
| Week 1 | 4,936 | 666 | 86.51% |
| Week 2 | 4,960 | 718 | 85.52% |
| Week 3 | 4,935 | 803 | 83.73% |
| Week 4 | 4,941 | 926 | 81.26% |

Compliance declined every week, falling by **5.25 percentage points** from Week 1 to Week 4.

### SQL and Pandas Validation

The SQL and pandas calculations agree on:
- Total delivered orders.
- Total late orders.
- Overall compliance.
- City-wise compliance.

This confirms that the baseline calculations are consistent across both methods.

## A4. Stakeholder Analysis

| Stakeholder | Influence | Interest | Engagement Approach |
|---|---|---|---|
| Finance | High | Low | Keep satisfied with the cost of each action. |
| Regional Operations Director and City Operations Heads | High | High | Manage closely with weekly reviews. |
| Data Team | Low | High | Monitor and contact when data or refresh support is needed. |
| Dark-Store Managers | Low | High | Keep informed with store-level performance figures. |

*Note: Stakeholder placement is an assumption.*

**Business Need:**

The Regional Operations Director needs to review SLA compliance by time, cluster and category every week so that corrective action can be prioritised for the segments contributing most to late deliveries.

---

# Part B – Segment and Diagnose

## B1. Delivery Performance by Time of Day

SQL file: `sql/04_compliance_by_daypart.sql`

| Day-Part | Delivered Orders | Late Orders | Compliance |
|---|---:|---:|---:|
| Morning | 3,509 | 274 | 92.19% |
| Midday | 3,253 | 240 | 92.62% |
| Afternoon | 3,739 | 268 | 92.83% |
| Evening | 7,387 | 2,197 | **70.26%** |
| Night | 1,884 | 134 | 92.89% |

**Finding:**

Evening is the only day-part below the 90% target.

Its compliance is just **70.26%**, while all other day-parts remain above 92%.

This makes Evening the most significant area for operational investigation.

## B2. Performance by Dark-Store Cluster

SQL file: `sql/05_cluster_rank.sql`

### Bengaluru

| Cluster | Delivered Orders | Late Orders | Compliance | Worst Rank |
|---|---:|---:|---:|---:|
| Whitefield | 2,478 | 633 | **74.46%** | 1 |
| Koramangala | 2,473 | 289 | 88.31% | 2 |
| Indiranagar | 2,399 | 276 | 88.50% | 3 |
| HSR Layout | 2,475 | 284 | 88.53% | 4 |

### Mumbai

| Cluster | Delivered Orders | Late Orders | Compliance | Worst Rank |
|---|---:|---:|---:|---:|
| Lower Parel | 2,534 | 420 | 83.43% | 1 |
| Andheri West | 2,466 | 404 | 83.62% | 2 |
| Powai | 2,460 | 402 | 83.66% | 3 |
| Bandra | 2,487 | 405 | 83.72% | 4 |

**Finding:**

Whitefield stands out as the weakest cluster, with only 74.46% compliance.

The other Bengaluru clusters perform between 88.31% and 88.53%.

Mumbai's cluster performance is relatively consistent, ranging from 83.43% to 83.72%. Therefore, the ranking differences in Mumbai are small.

## B3. Performance by Product Category

### Overall Category Performance

| Category | Orders | Late Orders | Compliance |
|---|---:|---:|---:|
| Fruits & Vegetables | 3,874 | 772 | 80.07% |
| Ice Cream & Frozen | 2,387 | 404 | 83.07% |
| Personal Care & Household | 1,877 | 285 | 84.82% |
| Grocery & Staples | 5,429 | 784 | 85.56% |
| Dairy & Bakery | 2,912 | 409 | 85.95% |
| Snacks & Beverages | 3,293 | 459 | 86.06% |

### Two Weakest Categories by City

| Category | Bengaluru | Mumbai |
|---|---:|---:|
| All other categories | 85.14% | 86.18% |
| Fruits & Vegetables | 85.99% | 74.34% |
| Ice Cream & Frozen | 81.89% | 84.23% |

### Category Performance by Day-Part

| Category | Evening | Other Hours |
|---|---:|---:|
| All other categories | 71.96% | 93.64% |
| Fruits & Vegetables | 61.35% | 88.77% |
| Ice Cream & Frozen | 72.34% | 93.67% |

### Share of Orders Placed in the Evening

| Category | Evening Orders |
|---|---:|
| All other categories | 36.80% |
| Fruits & Vegetables | 31.72% |
| Ice Cream & Frozen | 49.69% |

**Findings:**

- Fruits & Vegetables remains weak even after separating Evening orders from other hours, but this weakness is concentrated in Mumbai.
- Mumbai's Fruits & Vegetables compliance is 74.34%, compared with 85.99% in Bengaluru.
- Ice Cream & Frozen appears weak overall because 49.69% of its orders are placed in the Evening.
- Outside Evening hours, its performance is comparable to Grocery & Staples.

Therefore, Ice Cream & Frozen should not be treated as an independent operational bottleneck.

## B4. Top Three Bottleneck Patterns

Overall late rate: **15.74%**

Excess late orders measure the additional late orders in a segment compared with the number expected at the overall late rate.

### Bottleneck 1 – Day-Part

| Segment | Orders | Late Orders | Compliance | Excess Late Orders |
|---|---:|---:|---:|---:|
| Evening | 7,387 | 2,197 | 70.26% | 1,034.0 |
| Night | 1,884 | 134 | 92.89% | -162.6 |
| Midday | 3,253 | 240 | 92.62% | -272.2 |
| Morning | 3,509 | 274 | 92.19% | -278.5 |
| Afternoon | 3,739 | 268 | 92.83% | -320.7 |

### Bottleneck 2 – Cluster

| Segment | Orders | Late Orders | Compliance | Excess Late Orders |
|---|---:|---:|---:|---:|
| Whitefield | 2,478 | 633 | 74.46% | 242.9 |
| Lower Parel | 2,534 | 420 | 83.43% | 21.0 |
| Andheri West | 2,466 | 404 | 83.62% | 15.7 |
| Powai | 2,460 | 402 | 83.66% | 14.7 |
| Bandra | 2,487 | 405 | 83.72% | 13.4 |

### Bottleneck 3 – City and Category

| Segment | Orders | Late Orders | Compliance | Excess Late Orders |
|---|---:|---:|---:|---:|
| Mumbai × Fruits & Vegetables | 1,968 | 505 | 74.34% | 195.1 |
| Bengaluru × Ice Cream & Frozen | 1,176 | 213 | 81.89% | 27.8 |
| Mumbai × Ice Cream & Frozen | 1,211 | 191 | 84.23% | 0.3 |

### Final Bottleneck Ranking

| Rank | Segment | Orders | Compliance | Excess Late Orders |
|---|---|---:|---:|---:|
| 1 | Evening (19:00–21:59) | 7,387 | 70.26% | 1,034.0 |
| 2 | Whitefield | 2,478 | 74.46% | 242.9 |
| 3 | Mumbai – Fruits & Vegetables | 1,968 | 74.34% | 195.1 |

### Operational Hypotheses

**1. Evening**

Almost three in ten Evening orders are late.

Hypothesis: Order volume may be arriving faster than stores can pack and dispatch orders.

**2. Whitefield**

Approximately one in four Whitefield orders is late.

Hypothesis: Customer distance from stores may be contributing to longer delivery times.

**3. Mumbai – Fruits & Vegetables**

Approximately one in four orders in this segment is late.

Hypothesis: Weighing and packing fresh produce may take longer in Mumbai stores.

*These are hypotheses, not proven causes. The three segments overlap, so their excess late orders must not be added together.*

## B5. Statistical Evidence Check

The following table compares average delivery times using 95% confidence intervals.

| Comparison | Mean Segment | Mean Comparison | Gap | 95% CI |
|---|---:|---:|---:|---|
| Evening vs Other Day-Parts | 8.98 | 6.90 | 2.08 | 2.00–2.15 |
| Whitefield vs Other Clusters | 8.85 | 7.51 | 1.34 | 1.23–1.45 |
| Mumbai Fruits & Vegetables vs Other Mumbai Categories | 8.76 | 7.43 | 1.33 | 1.20–1.45 |
| Ice Cream vs Grocery, All Hours | 7.77 | 7.54 | 0.23 | 0.10–0.36 |
| Ice Cream vs Grocery, Outside Evening | 6.67 | 6.78 | -0.11 | -0.25–0.02 |

### Interpretation

- Evening deliveries take approximately 2.08 minutes longer than other day-parts. The confidence interval does not include zero.
- Whitefield deliveries take approximately 1.34 minutes longer than other clusters.
- Mumbai Fruits & Vegetables deliveries take approximately 1.33 minutes longer than other Mumbai categories.
- Ice Cream & Frozen is slightly slower than Grocery & Staples across all hours.
- However, outside Evening hours, the difference is not statistically clear because the confidence interval includes zero.

**Conclusion:** The Ice Cream & Frozen category is not an independent bottleneck. Its weaker overall performance is largely associated with its higher Evening order share.

---

# Part C – Dashboard Specification

The dashboard requirements for C1, C2 and C3 are documented separately in:

`dashboard_spec.md`

---

# Part D – AI-Assisted Analysis and Verification

## D1. First-Read Prompt

The first-read prompt was designed to analyse `orders_raw.csv` from an operations analyst's perspective.

It included:
- Dataset structure and column definitions.
- Date and time format.
- Delivered and cancelled order definitions.
- The 10-minute SLA rule.
- Instructions to calculate results using code.
- Instructions to identify duplicates, test records and inconsistent city names.
- A requirement to state assumptions instead of guessing.
- A requirement not to claim causes without evidence.

The requested output covered:
1. Rows, columns and date range.
2. Column profiles.
3. Data quality issues with row counts.
4. Three headline numbers with supporting code.
5. Questions for the data owner.

## D2. Audit of the AI Draft

The AI-generated draft was checked against the actual dataset. Eight claims were reviewed and corrected.

| No. | Incorrect Claim | Correct Finding | Error Type |
|---|---|---|---|
| 1 | The file contains 20,702 orders. | 20,702 is the raw row count. There are 20,432 real orders after cleaning. | Uncleaned rows counted as orders |
| 2 | Mumbai delivered 3,380 orders. | Mumbai delivered 9,947 orders. The 3,380 figure counts only rows with the exact spelling `Mumbai`. | Inconsistent labels |
| 3 | Average customer satisfaction is 4.2/5. | Cannot be calculated because no satisfaction column exists. | Invented figure |
| 4 | Almost every order meets the promise. | 3,113 orders were late, giving 84.26% compliance. | Average confused with compliance |
| 5 | Fastest delivery was a new record of 1.0 minute. | These records belong to `test_01`. The fastest real delivery was 2.6 minutes. | Test data treated as real |
| 6 | Compliance dropped by 12 points. | Compliance fell by 5.25 percentage points. | Arithmetic error |
| 7 | Late deliveries are caused by rider shortages. | The dataset contains no rider-related column, so the cause cannot be established. | Unsupported cause |
| 8 | The worst cluster should be closed. | Whitefield has 74.46% compliance, but the data does not support closing it. | Unsupported recommendation |

### Additional Verification

The audit also confirmed:
- Raw rows: 20,702.
- Real orders after cleaning: 20,432.
- Delivered orders: 19,772.
- Mean delivery time: 7.68 minutes.
- Late orders: 3,113 (15.74%).
- Fastest real delivery: 2.6 minutes.
- Weekly compliance decline: 5.25 percentage points.
- Rider-related columns: None.

### Cluster-Level Weekly Compliance

| Cluster | Week 1 | Week 2 | Week 3 | Week 4 |
|---|---:|---:|---:|---:|
| Andheri West | 87.73% | 86.12% | 80.06% | 80.54% |
| Bandra | 85.01% | 84.80% | 85.45% | 79.68% |
| HSR Layout | 91.71% | 90.79% | 87.56% | 84.01% |
| Indiranagar | 89.30% | 88.98% | 89.73% | 85.84% |
| Koramangala | 90.50% | 89.66% | 88.79% | 84.35% |
| Lower Parel | 86.52% | 83.78% | 81.82% | 81.65% |
| Powai | 85.49% | 84.59% | 83.99% | 80.80% |
| Whitefield | 76.50% | 75.83% | 72.05% | 73.20% |

## D3. Reusable Python Pipeline

The reusable pipeline was developed and tested using:

```bash
python pipeline.py
```

### Output

```text
Reconciliation
  Raw rows                    20702
  Exact duplicates removed      240
  Test records removed           30
  Clean rows                  20432
  Cancelled                     660
  Delivered                   19772

Overall compliance: 84.26%
  Bengaluru: 84.92%
  Mumbai: 83.60%

Worst cluster: Whitefield (74.46%)
```

The output matches the A1 reconciliation and the A3 overall and city-level results.

---

# Part E – Decision, Explainer and Quality

## E1. Decision Memo

**To:** Regional Operations Director

### Decision Required

Approve three operational investigations in the following order:

1. Evening capacity.
2. Whitefield cluster performance.
3. Fruits & Vegetables performance in Mumbai.

### Key Findings

Between 2 and 29 November 2026:
- Overall SLA compliance was 84.26%, against a 90% target.
- Compliance declined from 86.51% in Week 1 to 81.26% in Week 4.
- Evening compliance was only 70.26%.
- Whitefield had the weakest cluster compliance at 74.46%.
- Mumbai Fruits & Vegetables compliance was 74.34%, compared with 85.99% in Bengaluru.

Ice Cream & Frozen initially appears to be a bottleneck. However, its weaker overall performance is largely explained by the fact that 49.69% of its orders are placed in the Evening.

### Evidence Summary

| Pattern | Orders | Compliance | Excess Late Orders | Extra Minutes (95% CI) |
|---|---:|---:|---:|---|
| Evening | 7,387 | 70.26% | 1,034.0 | 2.00–2.15 |
| Whitefield | 2,478 | 74.46% | 242.9 | 1.23–1.45 |
| Mumbai Fruits & Vegetables | 1,968 | 74.34% | 195.1 | 1.20–1.45 |

Excess late orders are measured against the overall late rate of 15.74%.

The three patterns overlap and must not be added together.

### Recommendations and Ownership

**1. Evening Staffing Trial**

Run a two-week Evening staffing trial in Whitefield and one Mumbai cluster.

- Owner: City Operations Heads
- Due Date: 15 January 2027

**2. Whitefield Delivery Area Review**

Review the delivery area and the location of the two Whitefield stores.

- Owner: Bengaluru Operations Head
- Due Date: 22 January 2027

**3. Fruits & Vegetables Packing Review**

Measure packing time for Fruits & Vegetables orders in Mumbai stores for one week.

- Owner: Mumbai Dark-Store Managers
- Due Date: 22 January 2027

### Next Steps

- The Data Team should add packing time, rider and staffing columns by 29 January 2027.
- The Regional Operations Director should review the trial results against the 90% SLA target on 5 February 2027.

### Limitations

- The dataset is synthetic and covers only four weeks.
- There are no rider, weather or staffing columns.
- The actual causes of late deliveries cannot be established from the available data.
- All operational causes mentioned in B4 are hypotheses.
- Cancelled orders are excluded from SLA compliance.

## E2. Explainer for a Dark-Store Manager

**What does 84% compliance mean?**

Out of every 100 orders delivered, approximately 84 reached customers within 10 minutes, while around 16 did not.

Our target is 90 out of every 100 orders.

**Why is average delivery time not enough?**

The average delivery time is 7.68 minutes, which may sound reasonable.

However, averages can hide late deliveries.

For example, if one order takes 5 minutes and another takes 11 minutes, the average is 8 minutes. Even though the average looks good, one customer still waited longer than promised.

The 10-minute promise applies to every customer, so we measure the percentage of orders delivered within the SLA rather than relying only on the average.

**What does a 95% confidence interval mean?**

A confidence interval gives a range of plausible values for the difference being measured.

For Evening deliveries, the average delivery time is approximately 2.08 minutes longer than other day-parts. Its 95% confidence interval is 2.00 to 2.15 minutes.

When a confidence interval includes zero, the data does not establish a clear difference.

That is the case for Ice Cream & Frozen compared with Grocery & Staples outside Evening hours. Therefore, we should not blame the ice cream category independently.

## E3. Extension – Weekly Evening Trend

SQL file: `sql/06_evening_trend.sql`

### Weekly Trend Analysis

| Week | Delivered Orders | Evening Share | Evening Compliance | Other-Hours Compliance | Overall Compliance |
|---|---:|---:|---:|---:|---:|
| Week 1 | 4,936 | 35.09% | 75.81% | 92.29% | 86.51% |
| Week 2 | 4,960 | 36.01% | 72.17% | 93.04% | 85.52% |
| Week 3 | 4,935 | 37.75% | 69.03% | 92.64% | 83.73% |
| Week 4 | 4,941 | 40.60% | 64.91% | 92.44% | 81.26% |

### Conclusion

The weekly decline comes from two factors:

1. The Evening share of total orders increased from 35.09% to 40.60%.
2. Evening compliance declined from 75.81% to 64.91%.

Outside Evening hours, compliance remained relatively stable between 92.29% and 93.04%.

### Impact of Evening Compliance

To understand the effect of Evening performance separately, the Evening share was held constant at its Week 1 level while Week 4 compliance rates were used.

```python
print(round(0.3509 * 64.91 + 0.6491 * 92.44, 2))
```

**Result: 82.78%**

Even if the Evening share had remained unchanged, overall compliance would still have fallen from 86.51% to 82.78%.

This indicates that the deterioration in Evening compliance contributed more to the overall decline than the increase in Evening order share.

## E4. AI Use and Individual Contribution

I completed the project work myself, including:

- Developing and writing the Python scripts.
- Preparing and running the SQL scripts.
- Performing data cleaning and analysis.
- Preparing the dashboard specification.
- Creating the written deliverables.
- Testing the project outputs.
- Comparing the results against the project brief.

I used Claude as a support tool during the project. I requested suggestions, explanations, feedback on my approach and help understanding or troubleshooting issues when required.

Claude supported my learning and review process, but I was responsible for the implementation, coding, analysis, decisions, documentation and testing.

### My Work Across Project Sections

- **A1:** Developed the data-cleaning work and verified reconciliation counts and city-name standardisation.
- **A2–A3:** Prepared the KPI definition and SQL queries, then validated overall, city-wise and weekly compliance against pandas calculations.
- **A4:** Created the stakeholder grid and business need statement.
- **B1–B5:** Completed the segment analysis for day-part, cluster and category; calculated bottleneck patterns and confidence intervals; and reviewed the supporting evidence.
- **C1–C3:** Prepared the dashboard specification in `dashboard_spec.md`.
- **D1–D3:** Prepared the first-read prompt, audited the draft claims and developed and tested the reusable pipeline.
- **E1–E3:** Prepared the decision memo and manager explainer and completed the Evening trend analysis.
- **E4–E5:** Documented AI usage and reviewed the repository and project deliverables.

### Validation

I ran the project scripts on my computer and checked the results against the project brief.

The validation included:
- Running `make_data.py`.
- Running `clean.py`.
- Running `analysis.py`.
- Running `pipeline.py`.
- Checking row counts against the brief's checkpoints.
- Comparing SQL and pandas results.
- Verifying overall and city-level compliance figures.

The detailed AI-use documentation is available in:

`docs/AI_LOG.md`

## E5. Engineering and Documentation Quality

The following checks were completed:

- Answers are organised in the correct order and labelled with their task numbers.
- Required files are present: `README.md`, `make_data.py`, `clean.py`, `pipeline.py`, `analysis.py`, the `sql/` directory and `dashboard_spec.md`.
- `make_data.py`, `clean.py` and `pipeline.py` run in sequence from a clean checkout without manual code changes.
- Each SQL file begins with a comment explaining the question it answers.
- No files contain secrets or unused code.

---

# Final Conclusion

The analysis identifies three main areas contributing to missed 10-minute deliveries:

1. **Evening operations:** 70.26% compliance, making it the largest bottleneck.
2. **Whitefield cluster:** 74.46% compliance, significantly weaker than other Bengaluru clusters.
3. **Mumbai Fruits & Vegetables:** 74.34% compliance, indicating a category-specific issue in Mumbai.

Overall SLA compliance is 84.26%, below the 90% target.

The strongest priority is to investigate Evening capacity, followed by Whitefield operations and Mumbai fresh-produce packing.

Further operational data, particularly rider, staffing and packing-time information, is needed to establish the actual causes and measure the impact of corrective actions.

---

**Submitted by: Kush Agarwal**  
**Project: Blinkit – Quick-Commerce Delivery SLA Diagnostic**
