# Business findings: historical credit-card payment risk

## Business question

Which patterns in this historical portfolio could help a team prioritize account monitoring, and what should not be inferred from them?

## What the data shows

The cleaned dataset contains 29,965 accounts, of which 6,630 (22.13%) have a recorded next-month default. These are historical observations from one Taiwan credit-card portfolio, not current customers.

On the fixed stratified holdout, K-means segment 0 had 425 observed defaults among 694 accounts (61.24%). The other held-out segments ranged from 16.32% to 17.68%. Segment IDs are arbitrary; the groups summarize repayment and utilization patterns and are not validated risk grades.

Across all cleaned records, the observed default rate was 11.71% for accounts with no positive repayment-delay fields and 70.30% for accounts with six. The count is the number of positive status codes across the six source periods. It is descriptive, and the small six-delay group has 1,340 accounts.

From April to September 2005, average billed amounts rose from NT$38,917.01 to NT$51,283.01. The share with a positive delay code rose from 10.27% to 22.68% across those same statement periods. These are aggregate summaries of the same historical cohort, not monthly snapshots of changing customers.

## Recommendations for a business manager

1. **Review repeated payment delays as a monitoring signal.** Give accounts with several recent positive delay fields a closer manual review, because the observed rate increased across delay-count groups. Keep the count visible so reviewers can see what drives the flag; do not make an automated decision from this association alone.
2. **Investigate held-out segment 0 before using segments operationally.** Its observed rate was 61.24%, compared with 16.32%–17.68% for the other segments. Examine the repayment and utilization characteristics behind that cluster and validate the pattern on a new sample before designing any customer action.
3. **Track bills and repayment delays together in a recurring portfolio report.** In this historical sample, both aggregate measures rose from April through September. A live business report should use dated monthly snapshots and consistent definitions so a manager can tell whether a pattern is recurring in current operations.

## Limitations

The model comparison and K-means segment rates use one stratified 80/20 split with a fixed seed. The data are from one historical 2005 portfolio and results have not been externally validated. The segment findings describe the held-out portion of that same dataset. Group differences show association, not causation. Age, education, and marital-status fields are present in the source and were used for the historical model; they should not be treated as acceptable decision criteria for real credit actions without appropriate legal, fairness, and governance review. This analysis is educational and is not a lending decision system.

*All counts, rates, and amounts above were calculated from the project’s cleaned SQLite cohort using the reproducible SQL/Python analysis.*
