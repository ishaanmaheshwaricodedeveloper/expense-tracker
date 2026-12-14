# Expense review for 2025

## Data quality

The sample started with 606 rows. Five transaction IDs were repeated. Two dates were invalid, one date was outside 2025, one amount was missing and one was zero. The [rejection log](../data/processed/rejected.csv) preserves the original entries and reasons.

Of the 596 accepted rows, 566 had a recognised category. Description keywords resolved another 24. The last six were kept as Uncategorised so the totals still included ₹3,144.21.

| Check | Sample result |
| --- | --- |
| Missing category | TXN00045 was assigned to Food & Dining from “Swiggy order”. TXN00046 remained Uncategorised. |
| Refund | Six refunds reduced gross spending of ₹296,576.53 by ₹4,818.00. |
| Month end | The ₹1,299 refund on 30 June reduced June spending to ₹21,547.06. It did not affect July. |
| Monthly reconciliation | All 12 Python totals matched the supplied reference CSV to the paise. |

## Findings

Annual net spending was ₹291,758.53. Housing accounted for ₹90,000 and food and dining for ₹74,013.95. Together they made up 56.2% of annual spending.

Only two months exceeded the overall monthly limit.

| Month | Net spend | Over budget |
| --- | ---: | ---: |
| March | ₹27,122.45 | ₹1,122.45 |
| December | ₹30,677.63 | ₹4,677.63 |

December shopping came to ₹6,869.52 against a ₹3,500 category budget. Reviewing those purchases would be a useful first step before raising the monthly limit.

## Database and dashboard checks

The Oracle checks expect the two breaches above. In Power BI, selecting December should show ₹30,677.63 and selecting Shopping within December should narrow that to ₹6,869.52. The video illustrates the sample results using the processed CSV.
