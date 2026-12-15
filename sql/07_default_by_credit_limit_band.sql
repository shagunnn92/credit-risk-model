-- Business question: how does observed default vary by assigned credit-limit band?
-- Bands use the historical credit limit in New Taiwan dollars (NT$). The result is
-- descriptive and is not a recommendation to change anyone's credit limit.
SELECT
    CASE
        WHEN limit_bal < 50000 THEN 'Under NT$50k'
        WHEN limit_bal < 100000 THEN 'NT$50k-99k'
        WHEN limit_bal < 200000 THEN 'NT$100k-199k'
        ELSE 'NT$200k+'
    END AS credit_limit_band,
    COUNT(*) AS account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customers
GROUP BY credit_limit_band
ORDER BY MIN(limit_bal);
