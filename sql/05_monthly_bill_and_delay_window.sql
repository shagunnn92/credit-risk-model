-- Business question: how did average bills and late-payment frequency move over
-- the six statement months, and which month had the largest average bill?
-- UCI suffix 6 is April 2005 and suffix 1 is September 2005. PAY_6 aligns to
-- BILL_AMT6 (April); PAY_0 aligns to BILL_AMT1 (September). LAG compares each
-- month with the preceding month; RANK orders months by their average bill.
WITH monthly_rows AS (
    SELECT 6 AS month_order, 'Apr 2005' AS month, bill_amt6 AS bill_amt,
           CASE WHEN pay_6 > 0 THEN 1 ELSE 0 END AS delayed
    FROM customers
    UNION ALL
    SELECT 5, 'May 2005', bill_amt5, CASE WHEN pay_5 > 0 THEN 1 ELSE 0 END FROM customers
    UNION ALL
    SELECT 4, 'Jun 2005', bill_amt4, CASE WHEN pay_4 > 0 THEN 1 ELSE 0 END FROM customers
    UNION ALL
    SELECT 3, 'Jul 2005', bill_amt3, CASE WHEN pay_3 > 0 THEN 1 ELSE 0 END FROM customers
    UNION ALL
    SELECT 2, 'Aug 2005', bill_amt2, CASE WHEN pay_2 > 0 THEN 1 ELSE 0 END FROM customers
    UNION ALL
    SELECT 1, 'Sep 2005', bill_amt1, CASE WHEN pay_0 > 0 THEN 1 ELSE 0 END FROM customers
), monthly_summary AS (
    SELECT month_order, month,
           AVG(bill_amt) AS average_bill_amount,
           AVG(delayed) AS delayed_payment_share
    FROM monthly_rows
    GROUP BY month_order, month
), compared AS (
    SELECT month_order, month, average_bill_amount, delayed_payment_share,
           LAG(average_bill_amount) OVER (ORDER BY month_order DESC) AS prior_month_average_bill,
           RANK() OVER (ORDER BY average_bill_amount DESC) AS bill_amount_rank
    FROM monthly_summary
)
SELECT month, average_bill_amount,
       average_bill_amount - prior_month_average_bill AS change_from_prior_month,
       delayed_payment_share, bill_amount_rank
FROM compared
ORDER BY month_order DESC;
