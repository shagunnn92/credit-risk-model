-- Business question: what default frequency was observed in each held-out K-means segment?
-- Segments are arbitrary cluster IDs. We report only the test split so this summary
-- describes records not used to fit the clustering model.
SELECT
    CAST(segment AS INTEGER) AS segment,
    COUNT(*) AS test_account_count,
    SUM(default_flag) AS default_count,
    1.0 * SUM(default_flag) / COUNT(*) AS default_rate
FROM customers
WHERE is_test = 1 AND segment IS NOT NULL
GROUP BY segment
ORDER BY segment;
