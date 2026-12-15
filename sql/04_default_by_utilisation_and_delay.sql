-- Business question: how do repayment delay and credit utilisation relate to observed default?
-- The CTE first creates one row of customer-level features. Utilisation is average
-- billed amount divided by credit limit; delayed_months counts positive PAY fields
-- (the source's positive repayment-status codes mean months past due). We then
-- group by readable bands. This describes association, not cause.
WITH customer_features AS (
    SELECT
        record_id,
        default_flag,
        CASE
            WHEN limit_bal = 0 OR limit_bal IS NULL THEN NULL
            ELSE 100.0 * avg_bill_amt / limit_bal
        END AS utilisation_pct,
        (CASE WHEN pay_0 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_2 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_3 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_4 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_5 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_6 > 0 THEN 1 ELSE 0 END) AS delayed_months
    FROM customers
), banded AS (
    SELECT
        default_flag,
        delayed_months,
        CASE
            WHEN utilisation_pct IS NULL THEN 'Unknown'
            WHEN utilisation_pct < 30 THEN 'Under 30%'
            WHEN utilisation_pct < 60 THEN '30-59%'
            WHEN utilisation_pct < 90 THEN '60-89%'
            ELSE '90%+'
        END AS utilisation_band
    FROM customer_features
)
SELECT
    utilisation_band,
    delayed_months,
    COUNT(*) AS account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM banded
GROUP BY utilisation_band, delayed_months
ORDER BY CASE utilisation_band
             WHEN 'Under 30%' THEN 1 WHEN '30-59%' THEN 2
             WHEN '60-89%' THEN 3 WHEN '90%+' THEN 4 ELSE 5
         END,
         delayed_months;
