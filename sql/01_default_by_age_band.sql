-- Business question: how does observed next-month default vary across age groups?
-- Each row is an age band; account_count is the denominator and default_rate is the
-- share of cleaned accounts in that band whose recorded target is 1.
SELECT
    CASE
        WHEN age < 30 THEN 'Under 30'
        WHEN age < 40 THEN '30-39'
        WHEN age < 50 THEN '40-49'
        WHEN age < 60 THEN '50-59'
        ELSE '60+'
    END AS age_band,
    COUNT(*) AS account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customers
GROUP BY age_band
ORDER BY MIN(age);
