-- Business question: how does recorded default differ by the dataset's education code?
-- The source encodes education as categories. We retain the original code rather
-- than guess meanings for the less common/unknown codes.
SELECT
    education AS education_code,
    COUNT(*) AS account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customers
GROUP BY education
ORDER BY education;
