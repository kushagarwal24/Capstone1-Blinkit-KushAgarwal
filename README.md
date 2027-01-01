# Blinkit - Quick-Commerce Delivery SLA Diagnostic

**Submitted by:** Kush Agarwal

**Enrollment number:** we_da_en_ii_2608362

**Batch:** WE-DA-EN-II-2608

Where do the 10-minute delivery misses in Mumbai and Bengaluru come from? The data is synthetic and covers 2 to 29 November 2026.

**Run order** (Python 3.9 or later, from the repository root):

```
pip install pandas numpy
python make_data.py
python clean.py
python pipeline.py
python analysis.py
```

`analysis.py` runs every file in `sql/` in an in-memory SQLite database and then runs the pandas analysis. The dashboard specification (C1 to C3) is in `dashboard_spec.md`.

# Part A: Clean data and the baseline

## A1 Clean the data

```
A1 reconciliation
                    item  rows
                Raw rows 20702
Exact duplicates removed   240
    Test records removed    30
              Clean rows 20432
               Cancelled   660
               Delivered 19772
City spellings before: ['Bangalore', 'Bengaluru', 'Mumbai', 'Mumbai ', 'bengaluru', 'mumbai', 'test']
City spellings after: ['Bengaluru', 'Mumbai']
```

All counts match the checkpoints in the brief.

| Step | What would go wrong if it were skipped |
|---|---|
| Remove exact duplicate rows | 240 orders would be counted twice, so order counts and late counts would be too high. |
| Remove test records | 30 fake 1.0-minute deliveries would count as on time and make compliance look better than it is. |
| Take city from dark_stores.csv | One city would be split into several spellings, and a filter on "Mumbai" would miss most Mumbai orders. |
| Bring in cluster | The raw file has no cluster column, so the cluster ranking in B2 could not be made. |

## A2 KPI card

| Field | SLA Compliance |
|---|---|
| Name | SLA Compliance |
| Definition | Share of delivered orders that reach the customer within 10 minutes of the order |
| Question Answered | Are we keeping the 10-minute promise? |
| Formula | delivered orders with delivery_minutes <= 10, divided by all delivered orders |
| Counted On | Delivered orders, after duplicates and test records are removed; cancelled orders are left out |
| Cut By | City, cluster, week, day-part, category |
| Target | 90% in every city |
| Starting Point | 84.26% (2 to 29 November 2026) |
| Owner | Regional operations director |
| Source | orders_clean.csv, made by clean.py |

```
A2: compliance with <= 10 and with < 10
 rule  on_time_orders  compliance_pct
<= 10           16659           84.26
 < 10           16486           83.38
Orders at exactly 10.0 minutes: 173
```

**Published version:** `<= 10`, which gives 84.26%, because the brief defines on time as 10 minutes or less.

**Why one symbol matters:** 173 delivered orders took exactly 10.0 minutes. Using `<` would call them late and lower compliance to 83.38% with no change in service.

## A3 Baseline in SQL

Files: `sql/01_overall_compliance.sql`, `sql/02_compliance_by_city.sql`, `sql/03_compliance_by_week.sql`.

```
A3: What share of all delivered orders arrives within 10 minutes?
 delivered_orders  late_orders  compliance_pct
            19772         3113           84.26

A3: How does SLA compliance differ between the two cities?
     city  delivered_orders  late_orders  compliance_pct
Bengaluru              9825         1482           84.92
   Mumbai              9947         1631           83.60

A3: Is SLA compliance falling from week to week?
 week  delivered_orders  late_orders  compliance_pct
    1              4936          666           86.51
    2              4960          718           85.52
    3              4935          803           83.73
    4              4941          926           81.26

A3: overall compliance in pandas
  scope  orders  late_orders  compliance_pct
overall   19772         3113           84.26

A3: compliance by city in pandas
     city  orders  late_orders  compliance_pct
Bengaluru    9825         1482           84.92
   Mumbai    9947         1631           83.60
```

SQL and pandas agree on orders, late orders and compliance, both overall and by city. Both cities are below the 90% target, and compliance falls every week.

## A4 Stakeholders

| | Lower interest | Higher interest |
|---|---|---|
| **Higher influence** | Finance: **keep satisfied** with the cost of each action | Regional operations director, city operations heads: **manage closely** with a weekly review |
| **Lower influence** | Data team: **monitor**, and contact when a column or a refresh is needed | Dark-store managers: **keep informed** with their own store's figures |

The placement is an **Assumption**.

| Ask | Need | Build |
|---|---|---|
| "Find out where the late deliveries come from." | To know which times, clusters and products to fix first | A ranked list of the top 3 bottlenecks and a regional dashboard |

**Need sentence:** The regional operations director needs to review SLA compliance by time, cluster and category weekly so that action goes first to the segments that cause the most late orders.

# Part B: Segment and diagnose

## B1 By time of day

File: `sql/04_compliance_by_daypart.sql`.

```
B1: At what time of day are orders late?
   day_part  delivered_orders  late_orders  compliance_pct
  1 Morning              3509          274           92.19
   2 Midday              3253          240           92.62
3 Afternoon              3739          268           92.83
  4 Evening              7387         2197           70.26
    5 Night              1884          134           92.89
```

The Evening is the only day-part below the 90% target, at 70.26%, while the other four are between 92.19% and 92.89%.

## B2 By dark-store cluster

File: `sql/05_cluster_rank.sql`.

```
B2: Which dark-store cluster has the worst late rate inside each city?
     city      cluster  delivered_orders  late_orders  compliance_pct  worst_rank
Bengaluru   Whitefield              2478          633           74.46           1
Bengaluru  Koramangala              2473          289           88.31           2
Bengaluru  Indiranagar              2399          276           88.50           3
Bengaluru   HSR Layout              2475          284           88.53           4
   Mumbai  Lower Parel              2534          420           83.43           1
   Mumbai Andheri West              2466          404           83.62           2
   Mumbai        Powai              2460          402           83.66           3
   Mumbai       Bandra              2487          405           83.72           4
```

Whitefield stands apart at 74.46%, far below the other Bengaluru clusters (88.31% to 88.53%), while the Mumbai ranks are not meaningful because all four clusters are between 83.43% and 83.72%.

## B3 By category

```
B3: compliance by category
                 category  orders  late_orders  compliance_pct
      Fruits & Vegetables    3874          772           80.07
       Ice Cream & Frozen    2387          404           83.07
Personal Care & Household    1877          285           84.82
        Grocery & Staples    5429          784           85.56
           Dairy & Bakery    2912          409           85.95
       Snacks & Beverages    3293          459           86.06

B3: compliance (%) of the two weakest categories by city
               group  Bengaluru  Mumbai
All other categories      85.14   86.18
 Fruits & Vegetables      85.99   74.34
  Ice Cream & Frozen      81.89   84.23

B3: compliance (%) of the two weakest categories by period
               group  Evening  Other hours
All other categories    71.96        93.64
 Fruits & Vegetables    61.35        88.77
  Ice Cream & Frozen    72.34        93.67

B3: share of orders placed in the Evening (%)
               group  evening_pct
All other categories        36.80
 Fruits & Vegetables        31.72
  Ice Cream & Frozen        49.69
```

The weakness of Fruits & Vegetables survives the Evening split (it is lower both in the Evening and in other hours), but only in Mumbai: at 74.34% it is far below the other categories there, while in Bengaluru it is not weak. The weakness of Ice Cream & Frozen does not survive the Evening split: it matches the other categories both in the Evening and in other hours, and it looks weak overall because 49.69% of its orders are placed in the Evening.

## B4 Top 3 bottleneck patterns

```
B4: overall late rate = 15.74%

B4: excess late orders by day_part
  segment  orders  late_orders  compliance_pct  excess_late
  Evening    7387         2197           70.26       1034.0
    Night    1884          134           92.89       -162.6
   Midday    3253          240           92.62       -272.2
  Morning    3509          274           92.19       -278.5
Afternoon    3739          268           92.83       -320.7

B4: excess late orders by cluster
     segment  orders  late_orders  compliance_pct  excess_late
  Whitefield    2478          633           74.46        242.9
 Lower Parel    2534          420           83.43         21.0
Andheri West    2466          404           83.62         15.7
       Powai    2460          402           83.66         14.7
      Bandra    2487          405           83.72         13.4
 Koramangala    2473          289           88.31       -100.4
 Indiranagar    2399          276           88.50       -101.7
  HSR Layout    2475          284           88.53       -105.7

B4: excess late orders by city_category
                              segment  orders  late_orders  compliance_pct  excess_late
         Mumbai x Fruits & Vegetables    1968          505           74.34        195.1
       Bengaluru x Ice Cream & Frozen    1176          213           81.89         27.8
          Mumbai x Ice Cream & Frozen    1211          191           84.23          0.3
           Bengaluru x Dairy & Bakery    1451          225           84.49         -3.5
   Mumbai x Personal Care & Household     934          143           84.69         -4.1
Bengaluru x Personal Care & Household     943          142           84.94         -6.5
        Bengaluru x Grocery & Staples    2704          404           85.06        -21.7
       Bengaluru x Snacks & Beverages    1645          231           85.96        -28.0
          Mumbai x Snacks & Beverages    1648          228           86.17        -31.5
      Bengaluru x Fruits & Vegetables    1906          267           85.99        -33.1
              Mumbai x Dairy & Bakery    1461          184           87.41        -46.0
           Mumbai x Grocery & Staples    2725          380           86.06        -49.0

B4: top 3 bottleneck patterns
 rank                      segment  orders  late_orders  compliance_pct  excess_late        family
    1                      Evening    7387         2197           70.26       1034.0      day_part
    2                   Whitefield    2478          633           74.46        242.9       cluster
    3 Mumbai x Fruits & Vegetables    1968          505           74.34        195.1 city_category
```

| Rank | Segment | Orders | Compliance | Excess late orders | Pattern | Hypothesis |
|---|---|---|---|---|---|---|
| 1 | Evening (19:00 to 21:59) | 7,387 | 70.26% | 1,034.0 | Almost three in ten Evening orders are late. | **Hypothesis:** orders arrive faster than the stores can pack and send them. |
| 2 | Whitefield | 2,478 | 74.46% | 242.9 | About one in four Whitefield orders is late, far more than in any other cluster. | **Hypothesis:** customers are further from the stores there. |
| 3 | Mumbai, Fruits & Vegetables | 1,968 | 74.34% | 195.1 | About one in four of these orders is late in Mumbai, but not in Bengaluru. | **Hypothesis:** weighing and packing fresh produce takes longer in the Mumbai stores. |

The three segments overlap, so their excess late orders must not be added together.

## B5 Evidence check

```
B5: 95% confidence intervals, in minutes
                                           comparison  mean_segment  mean_comparison   gap  ci_lower  ci_upper includes_zero
                           Evening vs other day-parts          8.98             6.90  2.08      2.00      2.15            no
                         Whitefield vs other clusters          8.85             7.51  1.34      1.23      1.45            no
Mumbai Fruits & Vegetables vs other Mumbai categories          8.76             7.43  1.33      1.20      1.45            no
                      Ice Cream vs Grocery, all hours          7.77             7.54  0.23      0.10      0.36            no
                Ice Cream vs Grocery, outside Evening          6.67             6.78 -0.11     -0.25      0.02           yes
```

- **Evening:** 2.00 to 2.15 minutes longer; the interval does not include zero.
- **Whitefield:** 1.23 to 1.45 minutes longer; the interval does not include zero.
- **Mumbai, Fruits & Vegetables:** 1.20 to 1.45 minutes longer; the interval does not include zero.
- **Ice Cream & Frozen against Grocery & Staples, all hours:** 0.10 to 0.36 minutes longer; the interval does not include zero.
- **Ice Cream & Frozen against Grocery & Staples, outside the Evening:** -0.25 to 0.02 minutes; the interval includes zero.

The pair of results says that Ice Cream & Frozen is not a bottleneck. The small gap over all hours disappears when Evening orders are removed, so it comes from when ice cream is ordered, not from the product.

# Part C: Dashboard specification

C1, C2 and C3 are in `dashboard_spec.md`.

# Part D: AI-assisted analysis with verification

## D1 First-read prompt

**Task.** Give a first read of `orders_raw.csv` for an operations analyst.

**Context.** One row per order record. Columns: order_id, customer_id, store_id, city, order_ts, category, status (text); items, order_value_inr (integer); distance_km, delivery_minutes (decimal). order_ts is YYYY-MM-DD HH:MM:SS. status is delivered or cancelled. Cancelled orders have a blank delivery_minutes. A delivered order is on time when delivery_minutes <= 10.

**Constraints.** Use only the listed columns. Compute everything with code. List assumptions instead of guessing. Say when a number cannot be computed. Check for duplicate rows, test records and different spellings before you count. Do not state causes.

**Format.**

1. Rows, columns and date range.
2. Column profile: type, blanks, distinct values, minimum and maximum.
3. Quality issues, each with a row count.
4. Three headline numbers, each with the code used.
5. Questions for the data owner.

## D2 Audit of the draft

In the pandas lines, `raw` is orders_raw.csv, `clean` is orders_clean.csv, and `d` is the delivered orders in `clean` with a `late` column (delivery_minutes > 10) and a `week` column (1 to 4).

| No. | Claim | Correct statement | Proof | Error type |
|---|---|---|---|---|
| 1 | "The file holds 20,702 orders" | 20,702 is the number of rows. There are 20,432 orders after removing 240 duplicates and 30 test records. | `len(raw)`, `clean.order_id.nunique()` | Rows counted as orders (uncleaned data) |
| 2 | "Mumbai delivered 3,380 orders" | Mumbai delivered 9,947 orders. 3,380 counts only the rows spelled exactly "Mumbai". | `(raw[raw.status == "delivered"].city == "Mumbai").sum()`, `(d.city == "Mumbai").sum()` | Inconsistent labels |
| 3 | "Average customer satisfaction is 4.2 out of 5" | This cannot be computed. The file has no satisfaction column. | `raw.columns` | Invented figure |
| 4 | "the 10-minute promise is met for almost every order" | The mean is 7.68 minutes, but 3,113 orders (15.74%) were late. Compliance is 84.26%. | `d.delivery_minutes.mean()`, `d.late.mean()` | Average used in place of a rate |
| 5 | "The fastest delivery took 1.0 minute, a new record" | All 1.0-minute rows belong to test_01. The fastest real delivery took 2.6 minutes. The file has no earlier data to support "record". | `raw.loc[raw.delivery_minutes == 1.0, "customer_id"].unique()`, `d.delivery_minutes.min()` | Test data treated as real |
| 6 | "a 12-point drop" | The fall from 86.51% to 81.26% is 5.25 points. | `100 - 100 * d.groupby("week").late.mean()` | Arithmetic error |
| 7 | "Late deliveries are caused by a shortage of riders" | Cause unknown. The file has no rider column. | `[c for c in raw.columns if "rider" in c]` returns an empty list | Unsupported cause |
| 8 | "Delays are skyrocketing everywhere, so the worst cluster should be closed" | Compliance fell 5.25 points over four weeks. Outside the Evening it did not fall: 92.29% in week 1 and 92.44% in week 4 (see E3). In Whitefield, the worst cluster, 74.46% of orders are on time, and nothing in the data supports closing it. | `d.pivot_table(index="cluster", columns="week", values="late")`, `sql/06_evening_trend.sql` | Exaggeration and unsupported recommendation |

```
D2: figures for the audit of the AI draft
1. raw rows: 20702 | real orders: 20432
2. raw rows spelled exactly 'Mumbai' and delivered: 3380 | Mumbai delivered orders: 9947
3. columns in the raw file: order_id, customer_id, store_id, city, order_ts, category, items, order_value_inr, distance_km, delivery_minutes, status
4. mean minutes: 7.68 | late orders: 3113 (15.74%)
5. customers with a 1.0-minute delivery in the raw file: ['test_01'] | fastest real delivery: 2.6
6. week 1: 86.51% | week 4: 81.26% | fall: 5.25 points
7. columns with 'rider' in the name: []

D2: 8. compliance (%) by cluster and week
     cluster     1     2     3     4
Andheri West 87.73 86.12 80.06 80.54
      Bandra 85.01 84.80 85.45 79.68
  HSR Layout 91.71 90.79 87.56 84.01
 Indiranagar 89.30 88.98 89.73 85.84
 Koramangala 90.50 89.66 88.79 84.35
 Lower Parel 86.52 83.78 81.82 81.65
       Powai 85.49 84.59 83.99 80.80
  Whitefield 76.50 75.83 72.05 73.20
```

## D3 Reusable pipeline

Output of `python pipeline.py`:

```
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

It matches the A1 reconciliation and the A3 overall and by-city figures.

# Part E: Decision, explainer, extension and quality

## E1 Decision memo

**To:** Regional operations director

### Decision Required

Approve three actions, in this order: Evening capacity, Whitefield, and Fruits & Vegetables in Mumbai.

### What We Found

From 2 to 29 November 2026, 84.26% of delivered orders arrived within 10 minutes, against the 90% target. Compliance fell from 86.51% in week 1 to 81.26% in week 4.

The Evening (19:00 to 21:59) is the main problem. Its compliance is 70.26%, while every other day-part is above 92%. Whitefield is the weakest cluster, at 74.46%. Fruits & Vegetables is weak in Mumbai (74.34%) but not in Bengaluru (85.99%).

Ice Cream & Frozen looks like a bottleneck but is not one. It is the second-weakest category because 49.69% of its orders come in the Evening. Outside the Evening, its delivery time is not clearly different from Grocery & Staples.

### Evidence

| Pattern | Orders | Compliance | Excess late orders | Extra minutes (95% interval) | Compared with |
|---|---|---|---|---|---|
| Evening | 7,387 | 70.26% | 1,034.0 | 2.00 to 2.15 | all other day-parts |
| Whitefield | 2,478 | 74.46% | 242.9 | 1.23 to 1.45 | all other clusters |
| Mumbai, Fruits & Vegetables | 1,968 | 74.34% | 195.1 | 1.20 to 1.45 | other Mumbai categories |

Excess late orders are counted against the overall late rate of 15.74%. The three patterns overlap, so they must not be added together.

### Recommendation

1. **Run** a two-week Evening staffing trial in Whitefield and in one Mumbai cluster. Owner: city operations heads. Due: 15 January 2027.
2. **Review** the Whitefield delivery area and the location of its two stores. Owner: Bengaluru operations head. Due: 22 January 2027.
3. **Time** the packing of Fruits & Vegetables orders in the Mumbai stores for one week. Owner: Mumbai dark-store managers. Due: 22 January 2027.

### Next Steps

The data team adds packing time, rider and staffing columns to the order data by 29 January 2027. The director reviews the trial against the 90% target on 5 February 2027.

### Limitations

- The data is synthetic and covers four weeks.
- It has no rider, weather or staffing columns. Cause unknown for all three patterns; the causes in B4 are hypotheses.
- Cancelled orders are not counted in compliance.

## E2 Explainer for a dark-store manager

"84% compliance" means that out of every 100 orders we delivered, about 84 reached the customer within 10 minutes and about 16 did not. Our target is 90 out of 100.

The average delivery takes 7.68 minutes, which sounds fine. But an average mixes fast and slow orders. One order in 5 minutes and one in 11 minutes average 8 minutes, yet one of those two customers still waited too long. The promise is made to each customer, so we count late orders instead of looking at the average.

A 95% interval shows how sure we are about a number. In the Evening, orders take about 2.08 minutes longer than at other times. The interval is 2.00 to 2.15 minutes, so the real difference is very likely in that range. If an interval includes zero, there may be no real difference at all. That is the case for ice cream against groceries outside the Evening, so we should not blame ice cream.

## E3 Extension: X3, trend

File: `sql/06_evening_trend.sql`.

```
E3 (X3): Does the weekly fall come from more Evening orders, a worse Evening, or both?
 week  delivered_orders  evening_share_pct  evening_compliance_pct  other_compliance_pct  compliance_pct
    1              4936              35.09                   75.81                 92.29           86.51
    2              4960              36.01                   72.17                 93.04           85.52
    3              4935              37.75                   69.03                 92.64           83.73
    4              4941              40.60                   64.91                 92.44           81.26
```

**Conclusion: both.** The Evening share of orders rose from 35.09% in week 1 to 40.60% in week 4, and Evening compliance fell from 75.81% to 64.91%. Outside the Evening, compliance stayed between 92.29% and 93.04%, so the other hours did not add to the fall.

To see which matters more, this line keeps the Evening share at its week 1 level and uses the week 4 compliance rates:

```
python -c "print(round(0.3509 * 64.91 + 0.6491 * 92.44, 2))"
82.78
```

With no change in the Evening share, compliance would still have fallen from 86.51% to 82.78%. So most of the 5.25-point fall comes from worse Evening compliance, and the rest from the larger Evening share.

## E4 AI-use log

The same log is in `docs/AI_LOG.md`.

I used Claude for every task in this project. Claude wrote the code, the SQL files and the text in this README. I set up the project folder, ran `make_data.py`, `clean.py`, `analysis.py` and `pipeline.py` on my own computer, and sent the output back at each step. The output matched the expected figures each time.

| Tool | Task | Prompt summary | What it got wrong | What I changed |
|---|---|---|---|---|
| Claude | A1 | Extract make_data.py and write clean.py | Nothing found | Nothing |
| Claude | A2, A3 | Write the KPI card, three SQL files and the pandas check | Nothing found | Nothing |
| Claude | A4 | Write the stakeholder grid | Not checked by a run | Nothing |
| Claude | B1 to B5 | Write two SQL files and the pandas analysis, and explain the results | Nothing found | Nothing |
| Claude | C1 to C3 | Write dashboard_spec.md from the output | Nothing found | Nothing |
| Claude | D1 | Write the first-read prompt | Not checked by a run | Nothing |
| Claude | D2 | Find and prove the eight errors in the supplied draft | Nothing found | Nothing |
| Claude | D3 | Write pipeline.py | Nothing found | Nothing |
| Claude | E1, E2 | Write the memo and the explainer | Not checked by a run | Nothing |
| Claude | E3 | Write the Evening trend SQL and the conclusion | Nothing found | Nothing |
| Claude | E4, E5 | Write this log and check the repository | Nothing found | Nothing |

**Validation note**

- **Sources:** the project brief, and the two CSV files made by make_data.py.
- **AI Usage:** Claude wrote the first version of every file.
- **Manual Checks:** I ran all four scripts on my computer. The row counts match the brief's checkpoints, and SQL and pandas give the same overall and by-city figures.
- **Changes Made:** none to the code.
- **Analysis Limits:** the data is synthetic, covers four weeks and has no rider, weather or staffing columns, so it cannot show a cause.

## E5 Engineering and documentation quality

- Answers are in order and labelled with their task numbers.
- The required files are in place: README.md, make_data.py (unchanged), clean.py, pipeline.py, analysis.py, sql/ and dashboard_spec.md.
- make_data.py, clean.py and pipeline.py run in order from a clean checkout without edits.
- Each SQL file opens with a comment naming the question it answers.
- No file holds secrets or unused code.
