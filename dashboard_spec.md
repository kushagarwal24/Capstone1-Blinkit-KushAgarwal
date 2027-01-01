# Blinkit regional SLA dashboard: specification

Data source: `orders_clean.csv`, delivered orders only (19,772 orders, 2 to 29 November 2026). All values below come from `analysis.py`, with the City filter set to All.

**Calculated fields**

| Field | Formula |
|---|---|
| Is Late | `IF [delivery_minutes] > 10 THEN 1 ELSE 0 END` |
| Compliance | `1 - AVG([Is Late])` |
| Week | `DATEDIFF('day', #2026-11-02#, [order_ts]) / 7`, rounded down, plus 1 |
| Day Part | Morning 07 to 10, Midday 11 to 14, Afternoon 15 to 18, Evening 19 to 21, Night 22 to 23 |
| Excess Late | `SUM([Is Late]) - COUNT([order_id]) * 0.15744` (0.15744 is the overall late rate, 3,113 / 19,772) |
| Meets Target | `[Compliance] >= 0.90` |

## C1 Five worksheets

| Worksheet | Question answered | Chart type | Columns shelf | Rows shelf | Marks (colour) | Filters | Values the view shows |
|---|---|---|---|---|---|---|---|
| 1. SLA Compliance | Are we meeting the 90% target? | Big number (text) | none | none | Text: Compliance, with "Target 90%" below it. Red, because it is below target | status = delivered; City | 84.26%, which is 5.74 points below the 90% target |
| 2. Compliance by Week | Is compliance falling? | Line, with a reference line at 90% | Week | Compliance | One dark blue line, labels on | status = delivered; City | Week 1: 86.51%; week 2: 85.52%; week 3: 83.73%; week 4: 81.26% |
| 3. Compliance by Day-part | At what time of day are orders late? | Vertical bar, with a reference line at 90% | Day Part | Compliance | Meets Target: green if yes, red if no | status = delivered; City | Morning 92.19%; Midday 92.62%; Afternoon 92.83%; Evening 70.26%; Night 92.89% |
| 4. Compliance by Cluster | Which clusters need action first? | Horizontal bar, sorted by Excess Late, largest first | Compliance | Cluster | Meets Target: green at or above 90%, red below | status = delivered; City; Top N by Excess Late | All 8 are red: Whitefield 74.46%; Lower Parel 83.43%; Andheri West 83.62%; Powai 83.66%; Bandra 83.72%; Koramangala 88.31%; Indiranagar 88.50%; HSR Layout 88.53%. At N = 5 the first five are shown |
| 5. Compliance by Category | Which products are late most often? | Horizontal bar, sorted lowest first | Compliance | Category | Meets Target: green if yes, red if no | status = delivered; City | All 6 are red: Fruits & Vegetables 80.07%; Ice Cream & Frozen 83.07%; Personal Care & Household 84.82%; Grocery & Staples 85.56%; Dairy & Bakery 85.95%; Snacks & Beverages 86.06% |

Green and red are also backed by the value label on each bar, so the view can be read without colour.

## C2 Interactivity

**City filter**

- Field: city. Values: All, Bengaluru, Mumbai. Default: All. Type: single-value list.
- Applied to all five worksheets.
- Check: the big number shows 84.92% for Bengaluru and 83.60% for Mumbai.

**Top-N parameter**

| Setting | Value |
|---|---|
| Name | Top N clusters |
| Data type | Integer |
| Current value | 5 |
| Range | 3 to 8, step 1 |
| Used in | Worksheet 4: filter on cluster, top [Top N clusters] by Excess Late |

At N = 5 the chart shows Whitefield (242.9 excess late orders), Lower Parel (21.0), Andheri West (15.7), Powai (14.7) and Bandra (13.4). With City set to Bengaluru or Mumbai there are only four clusters, so a value above 4 shows all four. The City filter is a context filter, so it is applied before the Top N.

**Annotations**

| Type | Placed on | Exact text | Values it refers to |
|---|---|---|---|
| Mark | Worksheet 4, Whitefield bar | "Whitefield: 74.46% on time, 242.9 more late orders than the network average rate would give" | Compliance 74.46%; excess late orders 242.9 |
| Point | Worksheet 2, week 4 at 81.26% | "Week 4: 81.26%, down 5.25 points from week 1" | Week 1 86.51%; week 4 81.26% |
| Area | Worksheet 3, around the Evening bar, 70% to 90% | "Evening, 19:00 to 21:59: 70.26%, the only day-part below the 90% target" | Evening 70.26%; the other four day-parts 92.19% to 92.89% |

The annotation texts describe the City = All view.

## C3 Layout and refresh

Canvas: 1200 x 768 pixels, fixed size.

| Order | Component | Position (x, y) | Size (w x h) |
|---|---|---|---|
| 1 | Title and date range | 0, 0 | 1200 x 60 |
| 2 | City filter and Top-N parameter | 0, 60 | 1200 x 48 |
| 3 | SLA Compliance big number | 0, 108 | 300 x 300 |
| 4 | Compliance by Week | 300, 108 | 450 x 300 |
| 5 | Compliance by Day-part | 750, 108 | 450 x 300 |
| 6 | Compliance by Cluster | 0, 408 | 600 x 360 |
| 7 | Compliance by Category | 600, 408 | 600 x 360 |

**Reason for the order:** the reader first sees whether the target is met, then whether it is getting worse, then when, where and for which products.

**Refresh:** once a day, at 06:00, before the first orders at 07:00. The regional review looks at daily and weekly patterns, so a real-time feed would add the cost of a live connection and constant queries without changing any decision.
