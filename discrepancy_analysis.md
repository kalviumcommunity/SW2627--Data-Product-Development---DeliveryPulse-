# Metrics Churn Discrepancy & Insight Validation Analysis

This document details the root cause investigation for the customer churn computation drift and outlines best practices for continuous metric validation.

---

## 🔍 Churn Metric Discrepancy Analysis

### 1. Observed Difference
During the initial validation run across a year-boundary (simulated date `2026-01-15` for previous month `December 2025` and current month `January 2026`):
- **SQL Churn Result**: `0` customers
- **Python Churn Result**: `8` customers
- **Variance**: `100.0%` discrepancy (`FAIL` status)

### 2. Investigation
- **Active cohort (Month N-1 / Dec 2025)**: Python filtered orders where date components matched year `2025` and month `12`, finding 20 active customers. The SQL subquery `MONTH(order_date) = MONTH('2026-01-15') - 1` evaluated the current month of `1`, subtracted 1, and looked for orders matching month `0`.
- **Resulting anomaly**: Month `0` is invalid in datetime systems. No orders matched this filter in SQL, leading to `0` active customers in cohort N-1. Therefore, SQL computed `0` churned customers.

### 3. Root Cause
The initial SQL churn query used the `MONTH()` function which strips the year context. Across year boundaries (such as transitioning from December to January), comparing month numbers without accounting for year change results in math errors (e.g. `1 - 1 = 0` instead of rolling back to month `12` of the prior year). Additionally, a simple month comparison without a year filter would erroneously aggregate orders from December of *any* previous year.

### 4. Fix Applied
The SQL query was updated to perform year-aware date range checks using SQLite datetime modifiers (or standard SQL `DATE_TRUNC` / `INTERVAL` logic in production):
- **Cohort N-1 (Previous Month)**: Filtered where `order_date >= date('2026-01-15', 'start of month', '-1 month')` and `order_date < date('2026-01-15', 'start of month')`.
- **Cohort N (Current Month)**: Filtered where `order_date >= date('2026-01-15', 'start of month')` and `order_date < date('2026-01-15', 'start of month', '+1 month')`.
This aligns with Python's year-aware dt filters.

### 5. Validation
After applying the fix, the validation script was re-run:
- **SQL Churn Result**: `8` customers
- **Python Churn Result**: `8` customers
- **Status**: `PASS` (0% variance)

---

## ❓ Follow-Up Answer: Why Manual Investigation Is Necessary

A validation script flags divergence, but manual investigation remains a critical step in data governance for several reasons:

1. **Tolerance Catches Divergence, Not Correctness**:
   - If SQL and Python calculations both incorporate the same wrong assumption, they will match (0% difference) but both return incorrect results. 
   - Conversely, when they diverge, a threshold flag only tells you that they disagree—it cannot tell you which calculation represents the true business intent. Auto-fixing would require choosing one layer as the "source of truth", which might propagate an incorrect formula.

2. **Creeping Drift Risk**:
   - A logic mismatch can cause metrics to drift slowly over time (e.g., fractional timezone differences that only shift a few transactions across day boundaries). 
   - If a script auto-fixed these discrepancies based on a tolerance threshold (e.g., auto-aligning to Python values), it would cover up a systemic parsing bug until it grew larger, masking the underlying issue.

3. **Selecting the "Correct" Calculation**:
   - Manual review is necessary to examine the business requirements. For instance, in a refund logic drift, the sales team may require gross revenue while finance requires net. Auto-fixing cannot make these business-context decisions; an analyst must align the definitions based on stakeholder agreements.

4. **Understanding and Preventing Future Issues**:
   - Investigating the root cause (e.g., discovering that a timezone offset is missing in database connectors) allows the engineering team to fix the data ingestion pipeline. Auto-fixing only masks the symptoms at the presentation layer while leaving the root data pipeline broken.
