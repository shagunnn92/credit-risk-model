-- Business question: how does observed default vary with the count of recent months
-- whose repayment-status code is positive? This is a simple monitoring-style cut.
WITH customer_delay AS (
    SELECT default_flag,
        (CASE WHEN pay_0 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_2 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_3 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_4 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_5 > 0 THEN 1 ELSE 0 END
         + CASE WHEN pay_6 > 0 THEN 1 ELSE 0 END) AS delayed_months
    FROM customers
)
SELECT delayed_months,
       COUNT(*) AS account_count,
       SUM(default_flag) AS default_count,
       1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customer_delay
GROUP BY delayed_months
ORDER BY delayed_months;
