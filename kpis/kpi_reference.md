# KPI Reference Document

This document provides formal definitions for the core business Key Performance Indicators (KPIs) to ensure all teams (Finance, Sales, Product, etc.) use a single source of truth.

## 1. Monthly Active Users (MAU)
- **Definition:** Distinct customers with at least one transaction in the last 30 days.
- **Formula:** `COUNT(DISTINCT customer_id) WHERE transaction_date >= TODAY() - 30 days`
- **Data Source:** `transactions` table (`customer_id`, `transaction_date`)
- **Target Range:** 5,000 - 6,000
- **Owner:** Product Manager
- **Update Frequency:** Daily
- **Notes:** Indicator of product engagement; seasonal dips in Q4.

## 2. Average Revenue Per User (ARPU)
- **Definition:** The average revenue generated per active user in a given period.
- **Formula:** `SUM(amount) / COUNT(DISTINCT customer_id)`
- **Data Source:** `transactions` table (`customer_id`, `amount`)
- **Target Range:** $45.00 - $65.00
- **Owner:** Finance Director
- **Update Frequency:** Weekly
- **Notes:** Tracks changes in customer spending habits and pricing tier changes.

## 3. Customer Churn Rate
- **Definition:** The percentage of customers who have stopped using the service within the last 30 days (no activity).
- **Formula:** `(Lost Customers in Period / Total Customers at Start of Period) * 100`
- **Data Source:** `customers` and `transactions` tables (`customer_id`, `status`, `last_activity_date`)
- **Target Range:** 2.0% - 5.0%
- **Owner:** Customer Success Manager
- **Update Frequency:** Monthly
- **Notes:** Critical for subscription and recurring revenue health. Varies by segment.

## 4. Payment Success Rate
- **Definition:** The percentage of payment attempts that are successfully processed.
- **Formula:** `(COUNT(successful_transactions) / COUNT(all_payment_attempts)) * 100`
- **Data Source:** `payment_logs` table (`transaction_id`, `status`)
- **Target Range:** 97.0% - 100.0%
- **Owner:** Engineering / Operations
- **Update Frequency:** Daily
- **Notes:** Drops below 95% usually indicate gateway outages or fraud rule misconfigurations.

## 5. Customer Acquisition Cost (CAC)
- **Definition:** Total marketing and sales cost to acquire a new customer.
- **Formula:** `Total Marketing & Sales Spend / New Customers Acquired`
- **Data Source:** `marketing_spend`, `customers` tables
- **Target Range:** $10.00 - $25.00
- **Owner:** Marketing Director
- **Update Frequency:** Monthly
- **Notes:** Must be compared against Customer Lifetime Value (LTV) for profitability insights.
