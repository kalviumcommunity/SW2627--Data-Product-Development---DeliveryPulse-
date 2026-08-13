import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# Ensure output directory exists
os.makedirs('output', exist_ok=True)

# Task 1: Threshold-Based Anomaly Detection
alert_rules = {
    'daily_revenue': {'min': 5000, 'max': 50000},
    'transaction_count': {'min': 100, 'max': 10000},
    'signup_rate': {'min': 10, 'max': 500}
}

def check_thresholds(metrics, rules):
    """Alert if metrics outside business thresholds."""
    alerts = []
    for metric_name, rule in rules.items():
        if metric_name not in metrics:
            continue
        value = metrics[metric_name]
        if value < rule['min']:
            alerts.append({
                'metric': metric_name,
                'value': value,
                'threshold': rule['min'],
                'direction': 'BELOW_MIN',
                'severity': 'HIGH'
            })
        elif value > rule['max']:
            alerts.append({
                'metric': metric_name,
                'value': value,
                'threshold': rule['max'],
                'direction': 'ABOVE_MAX',
                'severity': 'MEDIUM'
            })
    return alerts

# Task 2: Statistical Anomaly Detection with Z-Score
def detect_anomalies_zscore(series, threshold=2):
    """Flag values > N std dev from mean."""
    mean = series.mean()
    std = series.std()
    z_scores = np.abs((series - mean) / std)
    anomalies = series[z_scores > threshold]
    return anomalies, z_scores

# Task 3: Severity Classification
def classify_severity(value, mean, std):
    """Classify anomaly severity based on deviation."""
    z_score = abs((value - mean) / std)
    if z_score > 3:
        return 'CRITICAL'
    elif z_score > 2:
        return 'HIGH'
    elif z_score > 1.5:
        return 'MEDIUM'
    else:
        return 'LOW'

def generate_30day_data():
    """Generates synthetic 30-day time-series data with injected anomalies."""
    np.random.seed(42)
    end_date = datetime.now().date()
    dates = [end_date - timedelta(days=i) for i in range(29, -1, -1)]
    
    # Baseline normal metrics
    daily_revenue = np.random.normal(loc=10000, scale=1200, size=30)
    transaction_count = np.random.normal(loc=500, scale=60, size=30).astype(int)
    signup_rate = np.random.normal(loc=50, scale=10, size=30).astype(int)
    
    df = pd.DataFrame({
        'date': dates,
        'daily_revenue': daily_revenue,
        'transaction_count': transaction_count,
        'signup_rate': signup_rate
    })
    
    # Inject Tuesday Drop anomaly (daily_revenue drops to $2000, transaction_count drops to 50)
    # Find a Tuesday in the list
    tuesday_index = None
    for idx, d in enumerate(dates):
        if d.weekday() == 1:  # Tuesday is 1
            tuesday_index = idx
            break
            
    if tuesday_index is not None:
        df.loc[tuesday_index, 'daily_revenue'] = 2000.0
        df.loc[tuesday_index, 'transaction_count'] = 50
        df.loc[tuesday_index, 'signup_rate'] = 5
        print(f"[Info] Injected Tuesday anomaly on {dates[tuesday_index]}")
    else:
        # Fallback to index 15
        df.loc[15, 'daily_revenue'] = 2000.0
        df.loc[15, 'transaction_count'] = 50
        df.loc[15, 'signup_rate'] = 5
        print(f"[Info] Injected Tuesday anomaly on index 15 ({dates[15]})")
        
    # Inject an upper bound anomaly for signup rate to demonstrate ABOVE_MAX
    df.loc[22, 'signup_rate'] = 600
    
    df.set_index('date', inplace=True)
    return df

def main():
    print("=== Time-Series Anomaly Detection Pipeline ===")
    
    # Generate data
    df = generate_30day_data()
    
    # Let's perform Threshold checks for each day
    print("\n--- Running Threshold-Based Checks ---")
    threshold_violations = []
    for date, row in df.iterrows():
        today_metrics = {
            'daily_revenue': row['daily_revenue'],
            'transaction_count': row['transaction_count'],
            'signup_rate': row['signup_rate']
        }
        alerts = check_thresholds(today_metrics, alert_rules)
        for alert in alerts:
            alert['date'] = date
            threshold_violations.append(alert)
            print(f"[Threshold Alert] {date}: {alert['metric']} {alert['direction']} (Value: {alert['value']:.1f}, Limit: {alert['threshold']})")

    # Statistical Anomaly Detection for daily_revenue
    print("\n--- Running Statistical Anomaly Detection (Z-Score) ---")
    daily_revenue_series = df['daily_revenue']
    mean_rev = daily_revenue_series.mean()
    std_rev = daily_revenue_series.std()
    
    anomalies, z_scores = detect_anomalies_zscore(daily_revenue_series, threshold=2)
    print(f"Detected {len(anomalies)} statistical anomalies out of {len(daily_revenue_series)} days")
    
    # Severity classification & Logging
    anomaly_log = []
    for date, value in anomalies.items():
        severity = classify_severity(value, mean_rev, std_rev)
        expected_range_str = f"{mean_rev - 2 * std_rev:.0f} - {mean_rev + 2 * std_rev:.0f}"
        
        # Determine status
        status = 'OPEN'
        
        # Log entry
        anomaly_log.append({
            'timestamp': pd.Timestamp.now(),
            'anomaly_date': date,
            'metric': 'daily_revenue',
            'value': value,
            'expected_range': expected_range_str,
            'z_score': z_scores[date],
            'severity': severity,
            'status': status
        })
        print(f"  {date}: ${value:.1f} (Z-Score: {z_scores[date]:.2f}, Severity: {severity})")

    anomalies_df = pd.DataFrame(anomaly_log)
    if not anomalies_df.empty:
        anomalies_df.to_csv('output/anomalies_log.csv', index=False)
        print(f"\nLogged {len(anomalies_df)} anomalies to 'output/anomalies_log.csv'")
        
        # Alert only on HIGH+ severity
        high_severity_alerts = anomalies_df[anomalies_df['severity'].isin(['CRITICAL', 'HIGH'])]
        print(f"[Alert] {len(high_severity_alerts)} critical/high anomalies require immediate investigation:")
        for idx, row in high_severity_alerts.iterrows():
            print(f"  - {row['anomaly_date']}: ${row['value']:.1f} ({row['severity']})")
    else:
        print("\nNo statistical anomalies detected.")

    # Visualization
    print("\n--- Generating Visualization ---")
    fig, ax = plt.subplots(figsize=(14, 6))

    # Plot raw data
    ax.plot(df.index, df['daily_revenue'].values, marker='o', label='Daily Revenue', linewidth=2, color='#1f77b4')

    # Plot rolling average (7-day MA)
    rolling_avg = df['daily_revenue'].rolling(window=7, min_periods=1).mean()
    ax.plot(df.index, rolling_avg.values, label='7-day MA', color='#2ca02c', linewidth=2, linestyle='--')

    # Highlight anomalies
    for date, value in anomalies.items():
        ax.scatter(date, value, color='red', s=200, marker='X', zorder=5, label='Anomaly' if 'Anomaly' not in ax.get_legend_handles_labels()[1] else "")
        ax.annotate('ANOMALY', (date, value), xytext=(0, 10), 
                    textcoords='offset points', ha='center', fontweight='bold', color='red',
                    bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.5, ec="red"))

    # Shade expected range ±2σ
    ax.fill_between(df.index, mean_rev - 2 * std_rev, mean_rev + 2 * std_rev, alpha=0.15, color='#1f77b4', label='Expected Range ±2σ')

    ax.set_xlabel('Date')
    ax.set_ylabel('Revenue ($)')
    ax.set_title('Daily Revenue Time-Series with Flagged Anomalies', fontsize=14, fontweight='bold')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save visualization
    plot_path = 'output/anomaly_detection.png'
    plt.savefig(plot_path, dpi=150)
    print(f"Saved visualization to '{plot_path}'")
    plt.close()

if __name__ == "__main__":
    main()
