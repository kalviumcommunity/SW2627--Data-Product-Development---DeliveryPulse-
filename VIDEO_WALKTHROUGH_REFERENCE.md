# Before & After Comparison for Video Walkthrough

## Quick Visual Reference

### Key Transformations to Show in Video:

#### 1. Row with Missing Customer ID (DROPPED)
```
BEFORE:
customer_id,name,email,amount,category,region
,Diana,diana@example.com,500.00,C,East

AFTER:
(This row is GONE - dropped because customer_id is critical identifier)

Decision: DROP
Reason: Cannot trace customer without identifier
Risk: LOW - only 1 row out of 10 (10%)
```

#### 2. Bob's Missing Email (FILLED with Mode)
```
BEFORE:
2,Bob,,250.00,B,South
           ↑
          NULL

AFTER:
2.0,Bob,alice@example.com,250.0,B,South
           ↑
     Filled with mode
     (most frequent value)

Decision: MODE IMPUTATION
Strategy: alice@example.com (appeared 3 times in dataset)
Reason: Categorical value - mode preserves distribution
Risk: LOW - only 30% missing in this column
```

#### 3. Grace's Missing Amount (FILLED with Median)
```
BEFORE:
7,Grace,grace@example.com,,B,North
                          ↑
                        NULL

AFTER:
7.0,Grace,grace@example.com,187.875,B,North
                              ↑
                       Filled with median
                       (50th percentile)

Decision: MEDIAN IMPUTATION
Value Used: 187.875 (median of all amounts)
Reason: Numerical value - median resistant to outliers
Risk: LOW - only 10% missing, stable measure
Calculation: Sorted amounts = [100.5, 100.75, 150, 175.5, 187.88, 200.25, 250, 300, 425.75]
             Median (5th of 9) = 187.88
```

#### 4. Henry's Missing Category (FILLED with Mode)
```
BEFORE:
8,Henry,,300.00,,East
                 ↑
               NULL

AFTER:
8.0,Henry,alice@example.com,300.0,A,East
                                   ↑
                            Filled with mode
                            (category A)

Decision: MODE IMPUTATION
Strategy: A (appeared 3 times in dataset)
Reason: Categorical value - mode preserves distribution
Risk: LOW
```

#### 5. Jack's Missing Region (FILLED with Mode)
```
BEFORE:
10,Jack,jack@example.com,150.00,A,
                                  ↑
                                NULL

AFTER:
10.0,Jack,jack@example.com,150.0,A,North
                                     ↑
                              Filled with mode
                              (North appeared most)

Decision: MODE IMPUTATION
Strategy: North (appeared 2 times, tied with South)
Reason: Categorical value - mode preserves distribution
Risk: LOW
```

## Complete Summary Table

| Row | Issue | Column | Original | Filled With | Strategy | Decision |
|-----|-------|--------|----------|-------------|----------|----------|
| 4 | Missing ID | customer_id | NULL | (dropped) | Drop Rows | DELETE ROW |
| 2 | Missing cat | email | NULL | alice@example.com | Mode | FILL |
| 7 | Missing num | amount | NULL | 187.88 | Median | FILL |
| 8 | Missing cat | category | NULL | A | Mode | FILL |
| 8 | Missing cat | email | NULL | alice@example.com | Mode | FILL |
| 5 | Missing cat | email | NULL | alice@example.com | Mode | FILL |
| 10 | Missing cat | region | NULL | North | Mode | FILL |

## For Your Video - Talking Points with Data

### Point 1: Mean vs Median vs Mode
Show Grace's amount as example:
- All amounts: [100.5, 250, 100.75, 200.25, 175.5, NULL, 300, 425.75, 150]
- Mean = (100.5+250+100.75+200.25+175.5+300+425.75+150) / 8 = 212.66
- Median = 187.88 (middle value when sorted)
- Difference: 25 points! Mean inflated by outlier 425.75
- **Decision**: Use median because it ignores the outlier

### Point 2: Forward Fill
"We didn't use forward fill here because we don't have time-series data. But imagine if we did - like tracking account status over time. If account was 'Active' on Jan 1, and Jan 2's status is missing, we'd assume still 'Active'. That's forward fill."

### Point 3: Over-Imputation Risk  
Show the numbers:
- Before: 10 rows with 7 missing (70% of data has some NULL)
- After: 9 rows with 0 missing (100% complete)
- But: 1 row was REAL (dropped), 6 values were SYNTHETIC (filled)
- That means 6/54 cells are synthetic = 11% synthetic data
- **Key**: Always document this percentage

### Point 4: One Decision Example
"Let's walk through Grace's amount field. She spent NULL on category B in North region.
- Column type: Numerical
- Business meaning: Transaction amount
- Null count: 1 out of 10 (10%)
- Strategy: Median imputation
- Value: 187.88 (median of all other amounts)
- Why median? Because one outlier (425.75) would skew mean
- Risk: LOW - only 10% missing, median is robust
- Result: Grace's amount becomes 187.88 - typical transaction value"

### Point 5: Never Impute Customer ID
"Diana's row shows why. She's missing customer_id. We could fill it with:
- 'UNKNOWN'? No - creates fake customer
- Random ID? No - violates data integrity  
- 0? No - false customer
- Our decision: DELETE THE ROW

Why? We cannot trace Diana. We don't know which customer system she is. 
We can't link to transaction history. The record is fundamentally incomplete. 
The only right choice is to drop it. Only 1/10 rows affected, acceptable loss."

## Statistics for the Audit Trail

```json
{
  "imputation_summary": {
    "timestamp": "2026-07-21T14:04:35",
    "total_rows_before": 10,
    "total_rows_after": 9,
    "rows_dropped": 1,
    "total_nulls_before": 7,
    "total_nulls_after": 0,
    "strategies_used": {
      "drop_rows": 1,
      "median_imputation": 1,
      "mode_imputation": 4
    },
    "imputation_rate": "85.7% (6 out of 7 nulls filled)"
  }
}
```

---

**Use this comparison when recording your video to show real transformations and explain your decisions.**
