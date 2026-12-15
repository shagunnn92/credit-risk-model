-- Business question: how does recorded default differ by the dataset's marital-status code?
-- Codes remain as published by UCI; account_count makes the size of each group visible.
SELECT
    marriage AS marital_status_code,
    COUNT(*) AS account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customers
GROUP BY marriage
ORDER BY marriage;
