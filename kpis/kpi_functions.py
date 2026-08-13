import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta

def load_targets(file_path):
    """Loads KPI validation targets from a JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)

def generate_synthetic_data():
    """Generates synthetic transactions and customer data for KPI calculation."""
    np.random.seed(42)
    
    # Generate Customers
    n_customers = 6500
    customer_ids = np.arange(1, n_customers + 1)
    segments = np.random.choice(['Enterprise', 'SMB', 'Startup'], size=n_customers, p=[0.1, 0.4, 0.5])
    status = np.random.choice(['Active', 'Churned'], size=n_customers, p=[0.95, 0.05])
    
    customers_df = pd.DataFrame({
        'customer_id': customer_ids,
        'segment': segments,
        'status': status
    })
    
    # Generate Transactions (past 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    n_transactions = 15000
    tx_customer_ids = np.random.choice(customer_ids[status == 'Active'], size=n_transactions)
    tx_dates = [start_date + timedelta(days=np.random.randint(0, 31)) for _ in range(n_transactions)]
    tx_amounts = np.random.uniform(10, 150, size=n_transactions)
    tx_products = np.random.choice(['Delivery Pro', 'Standard', 'Basic'], size=n_transactions)
    tx_status = np.random.choice(['Success', 'Failed'], size=n_transactions, p=[0.96, 0.04]) # 96% success rate
    
    transactions_df = pd.DataFrame({
        'transaction_id': np.arange(1, n_transactions + 1),
        'customer_id': tx_customer_ids,
        'transaction_date': tx_dates,
        'amount': tx_amounts,
        'product': tx_products,
        'status': tx_status
    })
    
    # Generate Marketing Spend (for CAC)
    marketing_spend = 125000 # total spend
    new_customers_acquired = 5500
    
    return customers_df, transactions_df, marketing_spend, new_customers_acquired

# --- KPI Computation Functions ---

def calculate_mau(transactions_df):
    """Calculates Monthly Active Users (distinct users in last 30 days)."""
    # Assuming transactions_df is already filtered for last 30 days
    mau = transactions_df['customer_id'].nunique()
    return mau, f"{mau:,} users"

def calculate_arpu(transactions_df):
    """Calculates Average Revenue Per User."""
    successful_tx = transactions_df[transactions_df['status'] == 'Success']
    total_revenue = successful_tx['amount'].sum()
    unique_users = successful_tx['customer_id'].nunique()
    
    arpu = total_revenue / unique_users if unique_users > 0 else 0
    return arpu, f"${arpu:.2f}"

def calculate_churn_rate(customers_df):
    """Calculates Customer Churn Rate."""
    total_customers = len(customers_df)
    churned_customers = len(customers_df[customers_df['status'] == 'Churned'])
    
    churn_rate = churned_customers / total_customers if total_customers > 0 else 0
    return churn_rate, f"{churn_rate:.2%}"

def calculate_payment_success_rate(transactions_df):
    """Calculates Payment Success Rate."""
    total_attempts = len(transactions_df)
    successful_attempts = len(transactions_df[transactions_df['status'] == 'Success'])
    
    success_rate = successful_attempts / total_attempts if total_attempts > 0 else 0
    return success_rate, f"{success_rate:.2%}"

def calculate_cac(marketing_spend, new_customers_acquired):
    """Calculates Customer Acquisition Cost."""
    cac = marketing_spend / new_customers_acquired if new_customers_acquired > 0 else 0
    return cac, f"${cac:.2f}"

# --- Validation & Decomposition ---

def validate_kpis(kpi_results, targets):
    """Validates computed KPIs against target ranges."""
    validation_report = []
    
    for kpi_name, result in kpi_results.items():
        value = result['value']
        formatted = result['formatted']
        target = targets.get(kpi_name)
        
        if not target:
            continue
            
        min_val = target['min']
        max_val = target['max']
        
        status = "PASS"
        if value < min_val:
            status = f"ALERT: Below minimum ({min_val})"
        elif value > max_val:
            status = f"ALERT: Above maximum ({max_val})"
            
        validation_report.append({
            'KPI': target['description'],
            'Value': formatted,
            'Status': status,
            'Target Range': f"{min_val} - {max_val}"
        })
        
    return pd.DataFrame(validation_report)

def decompose_arpu(transactions_df, customers_df):
    """Decomposes ARPU by Customer Segment and Product."""
    df = pd.merge(transactions_df[transactions_df['status'] == 'Success'], customers_df, on='customer_id')
    
    # By Segment
    segment_metrics = df.groupby('segment').agg(
        revenue=('amount', 'sum'),
        users=('customer_id', 'nunique')
    )
    segment_metrics['arpu'] = segment_metrics['revenue'] / segment_metrics['users']
    segment_metrics['arpu_formatted'] = segment_metrics['arpu'].apply(lambda x: f"${x:.2f}")
    
    # By Product
    product_metrics = df.groupby('product').agg(
        revenue=('amount', 'sum'),
        tx_count=('transaction_id', 'count')
    )
    product_metrics['avg_order_value'] = product_metrics['revenue'] / product_metrics['tx_count']
    product_metrics['aov_formatted'] = product_metrics['avg_order_value'].apply(lambda x: f"${x:.2f}")
    
    return segment_metrics, product_metrics

def main():
    print("--- KPI Computation & Validation System ---")
    
    # 1. Load Data & Targets
    customers_df, transactions_df, spend, new_cust = generate_synthetic_data()
    targets_path = os.path.join(os.path.dirname(__file__), 'kpi_validation_targets.json')
    targets = load_targets(targets_path)
    
    # 2. Compute KPIs
    mau_val, mau_fmt = calculate_mau(transactions_df)
    arpu_val, arpu_fmt = calculate_arpu(transactions_df)
    churn_val, churn_fmt = calculate_churn_rate(customers_df)
    ps_val, ps_fmt = calculate_payment_success_rate(transactions_df)
    cac_val, cac_fmt = calculate_cac(spend, new_cust)
    
    kpi_results = {
        'MAU': {'value': mau_val, 'formatted': mau_fmt},
        'ARPU': {'value': arpu_val, 'formatted': arpu_fmt},
        'Churn_Rate': {'value': churn_val, 'formatted': churn_fmt},
        'Payment_Success_Rate': {'value': ps_val, 'formatted': ps_fmt},
        'CAC': {'value': cac_val, 'formatted': cac_fmt}
    }
    
    # 3. Validate Against Targets
    print("\n--- KPI Validation Report ---")
    report_df = validate_kpis(kpi_results, targets)
    print(report_df.to_string(index=False))
    
    # 4. KPI Decomposition
    print("\n--- KPI Decomposition: ARPU by Segment ---")
    seg_metrics, prod_metrics = decompose_arpu(transactions_df, customers_df)
    print(seg_metrics[['users', 'revenue', 'arpu_formatted']])
    
    print("\n--- KPI Decomposition: Revenue by Product ---")
    print(prod_metrics[['tx_count', 'revenue', 'aov_formatted']])

if __name__ == "__main__":
    main()
