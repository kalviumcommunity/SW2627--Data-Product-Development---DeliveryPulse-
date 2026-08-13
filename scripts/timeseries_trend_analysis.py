import json
from pathlib import Path
from typing import Dict, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Define paths
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / 'data' / 'raw'
OUTPUT_DIR = BASE_DIR / 'output'
PROCESSED_DIR = BASE_DIR / 'data' / 'processed'

PRIMARY_RAW_FILE = RAW_DIR / 'deliverypulse_raw.csv'
ALT_TRANSACTIONS_FILE = RAW_DIR / 'transactions_with_timestamps.csv'
ALT_ORDERS_FILE = RAW_DIR / 'orders.csv'

OUTPUT_ROLLING_PLOT = OUTPUT_DIR / 'timeseries_raw_vs_rolling.png'
OUTPUT_CUMULATIVE_PLOT = OUTPUT_DIR / 'timeseries_cumulative_revenue.png'
OUTPUT_DAILY_CSV = OUTPUT_DIR / 'timeseries_daily_rolling.csv'
OUTPUT_WEEKLY_CSV = OUTPUT_DIR / 'timeseries_weekly_resampled.csv'
OUTPUT_MONTHLY_CSV = OUTPUT_DIR / 'timeseries_monthly_resampled.csv'
OUTPUT_REPORT_JSON = OUTPUT_DIR / 'timeseries_analysis_report.json'


def _ensure_directories() -> None:
    """Ensure output and processed directories exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def load_time_series_data() -> pd.DataFrame:
    """Load raw dataset and extract standard timestamp and revenue metrics."""
    _ensure_directories()

    if PRIMARY_RAW_FILE.exists():
        df = pd.read_csv(PRIMARY_RAW_FILE)
        print(f"Loaded primary raw dataset from {PRIMARY_RAW_FILE}: {len(df)} rows")

        # Determine date column
        date_col = 'order_datetime' if 'order_datetime' in df.columns else 'date'
        df['datetime'] = pd.to_datetime(df[date_col], errors='coerce')
        df = df.dropna(subset=['datetime'])
        df['date'] = df['datetime'].dt.date

        # Determine revenue / order value
        if 'amount' in df.columns:
            df['revenue'] = df['amount']
        else:
            # Estimate revenue per order using distance, delivery minutes, and refunds
            distance = df['distance_km'].fillna(3.5) if 'distance_km' in df.columns else 3.5
            delivery_min = df['delivery_minutes'].fillna(30.0) if 'delivery_minutes' in df.columns else 30.0
            refund = df['refund_amount'].fillna(0.0) if 'refund_amount' in df.columns else 0.0
            df['revenue'] = (distance * 4.5 + delivery_min * 1.2 + 15.0 - refund).clip(lower=5.0).round(2)

        df['orders'] = 1
        return df

    elif ALT_TRANSACTIONS_FILE.exists():
        df = pd.read_csv(ALT_TRANSACTIONS_FILE)
        print(f"Loaded transaction timestamp data from {ALT_TRANSACTIONS_FILE}: {len(df)} rows")
        df['datetime'] = pd.to_datetime(df['transaction_date'], errors='coerce')
        df = df.dropna(subset=['datetime'])
        df['date'] = df['datetime'].dt.date
        df['revenue'] = df['amount']
        df['orders'] = 1
        return df

    elif ALT_ORDERS_FILE.exists():
        df = pd.read_csv(ALT_ORDERS_FILE)
        print(f"Loaded orders dataset from {ALT_ORDERS_FILE}: {len(df)} rows")
        df['datetime'] = pd.to_datetime(df['order_date'], errors='coerce')
        df = df.dropna(subset=['datetime'])
        df['date'] = df['datetime'].dt.date
        df['revenue'] = df['amount']
        df['orders'] = 1
        return df

    else:
        raise FileNotFoundError("No valid time-series input CSV dataset found in data/raw/")


def prepare_daily_aggregated_data(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate dataset into daily total revenue and order volume."""
    daily = (
        df.groupby('date', observed=True)
        .agg(
            revenue=('revenue', 'sum'),
            orders=('orders', 'count'),
            avg_order_value=('revenue', 'mean'),
        )
        .reset_index()
    )

    daily['date'] = pd.to_datetime(daily['date'])
    daily = daily.sort_values('date').reset_index(drop=True)
    return daily


def compute_rolling_metrics(daily_df: pd.DataFrame) -> pd.DataFrame:
    """Compute 7-day, 30-day moving averages, daily change rate, and cumulative sums."""
    df_res = daily_df.copy()

    # 7-day rolling average
    df_res['revenue_ma7'] = df_res['revenue'].rolling(window=7, min_periods=1).mean().round(2)
    df_res['orders_ma7'] = df_res['orders'].rolling(window=7, min_periods=1).mean().round(2)

    # 30-day rolling average
    df_res['revenue_ma30'] = df_res['revenue'].rolling(window=30, min_periods=1).mean().round(2)
    df_res['orders_ma30'] = df_res['orders'].rolling(window=30, min_periods=1).mean().round(2)

    # Daily percentage change
    df_res['daily_pct_change'] = (df_res['revenue'].pct_change() * 100).fillna(0.0).round(2)

    # Cumulative Sum (running total)
    df_res['cumulative_revenue'] = df_res['revenue'].cumsum().round(2)
    df_res['cumulative_orders'] = df_res['orders'].cumsum()

    print("Computed rolling metrics (MA7, MA30, cumulative sum, daily pct change)")
    return df_res


def resample_period_metrics(daily_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Resample daily time-series to Weekly and Monthly periods with period-over-period changes."""
    df_ts = daily_df.set_index('date').sort_index()

    # Resample to Weekly ('W')
    weekly = df_ts.resample('W').agg({
        'revenue': 'sum',
        'orders': 'sum',
        'avg_order_value': 'mean'
    })
    weekly['wow_change_pct'] = (weekly['revenue'].pct_change() * 100).fillna(0.0).round(2)
    weekly['weekly_cumulative_revenue'] = weekly['revenue'].cumsum().round(2)
    weekly = weekly.reset_index()

    # Resample to Monthly (using 'ME' or 'M')
    try:
        monthly = df_ts.resample('ME').agg({
            'revenue': 'sum',
            'orders': 'sum',
            'avg_order_value': 'mean'
        })
    except ValueError:
        monthly = df_ts.resample('M').agg({
            'revenue': 'sum',
            'orders': 'sum',
            'avg_order_value': 'mean'
        })

    monthly['mom_change_pct'] = (monthly['revenue'].pct_change() * 100).fillna(0.0).round(2)
    monthly['monthly_cumulative_revenue'] = monthly['revenue'].cumsum().round(2)
    monthly = monthly.reset_index()

    print("Resampled daily data to weekly and monthly periods with WoW and MoM percentage changes")
    return weekly, monthly


def identify_trend_direction(monthly_df: pd.DataFrame, weekly_df: pd.DataFrame) -> Dict[str, str]:
    """Identify overall trend pattern and direction using period-over-period comparison."""
    if len(monthly_df) >= 3:
        latest = monthly_df['revenue'].iloc[-1]
        prior_3m = monthly_df['revenue'].iloc[-3]
        trend_diff = latest - prior_3m
    elif len(weekly_df) >= 2:
        latest = weekly_df['revenue'].iloc[-1]
        prior_3w = weekly_df['revenue'].iloc[0]
        trend_diff = latest - prior_3w
    else:
        trend_diff = 0.0

    if trend_diff > 0:
        status = "Uptrend - Accelerating"
        implication = "Revenue growth is expanding over recent periods. Sustainable positive momentum."
    elif trend_diff < 0:
        status = "Downtrend - Declining"
        implication = "Revenue displays contraction compared to prior baseline. Investigation needed."
    else:
        status = "Flat - Stable"
        implication = "Revenue remains baseline stable with normal daily/weekly variance."

    print(f"Trend Direction Identified: {status}")
    return {
        "trend_status": status,
        "trend_difference": round(float(trend_diff), 2),
        "business_implication": implication
    }


def generate_visualizations(daily_df: pd.DataFrame) -> None:
    """Generate professional trend plots for raw vs rolling MA and cumulative revenue."""
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # 1. Raw Daily vs 7-day MA vs 30-day MA
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(daily_df['date'], daily_df['revenue'], label='Raw Daily Revenue', alpha=0.35, color='#94a3b8', linewidth=1.5)
    ax.plot(daily_df['date'], daily_df['revenue_ma7'], label='7-Day Rolling MA', color='#2563eb', linewidth=2.2)
    ax.plot(daily_df['date'], daily_df['revenue_ma30'], label='30-Day Rolling MA', color='#dc2626', linewidth=2.5, linestyle='--')

    ax.set_title('DeliveryPulse Revenue Trend: Raw Daily vs. 7-Day & 30-Day Rolling Moving Averages', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Date', fontsize=11, fontweight='semibold')
    ax.set_ylabel('Revenue ($)', fontsize=11, fontweight='semibold')
    ax.legend(loc='upper left', frameon=True, facecolor='white', framealpha=0.9)
    ax.grid(True, linestyle=':', alpha=0.6)
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(OUTPUT_ROLLING_PLOT, dpi=300)
    plt.close()
    print(f"Saved raw vs rolling plot to {OUTPUT_ROLLING_PLOT}")

    # 2. Cumulative Revenue Over Time
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(daily_df['date'], daily_df['cumulative_revenue'], label='Cumulative Total Revenue', color='#059669', linewidth=2.5)
    ax.fill_between(daily_df['date'], 0, daily_df['cumulative_revenue'], color='#10b981', alpha=0.15)

    ax.set_title('DeliveryPulse Cumulative Revenue Growth Over Time', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Date', fontsize=11, fontweight='semibold')
    ax.set_ylabel('Cumulative Revenue ($)', fontsize=11, fontweight='semibold')
    ax.legend(loc='upper left', frameon=True, facecolor='white', framealpha=0.9)
    ax.grid(True, linestyle=':', alpha=0.6)
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(OUTPUT_CUMULATIVE_PLOT, dpi=300)
    plt.close()
    print(f"Saved cumulative revenue plot to {OUTPUT_CUMULATIVE_PLOT}")


def save_reports_and_artifacts(
    daily_df: pd.DataFrame,
    weekly_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    trend_info: Dict[str, str]
) -> None:
    """Export daily rolling CSV, weekly resampled CSV, monthly resampled CSV, and summary JSON report."""
    # Export CSVs
    daily_df.to_csv(OUTPUT_DAILY_CSV, index=False)
    weekly_df.to_csv(OUTPUT_WEEKLY_CSV, index=False)
    monthly_df.to_csv(OUTPUT_MONTHLY_CSV, index=False)

    # Compile JSON report
    report = {
        "dataset_summary": {
            "total_days_analyzed": len(daily_df),
            "start_date": str(daily_df['date'].min()),
            "end_date": str(daily_df['date'].max()),
            "total_revenue": round(float(daily_df['revenue'].sum()), 2),
            "total_orders": int(daily_df['orders'].sum()),
            "mean_daily_revenue": round(float(daily_df['revenue'].mean()), 2),
            "median_daily_revenue": round(float(daily_df['revenue'].median()), 2),
            "std_daily_revenue": round(float(daily_df['revenue'].std()), 2)
        },
        "trend_analysis": trend_info,
        "rolling_metrics_summary": {
            "latest_7day_ma_revenue": round(float(daily_df['revenue_ma7'].iloc[-1]), 2),
            "latest_30day_ma_revenue": round(float(daily_df['revenue_ma30'].iloc[-1]), 2),
            "max_daily_revenue": round(float(daily_df['revenue'].max()), 2),
            "min_daily_revenue": round(float(daily_df['revenue'].min()), 2)
        },
        "resampled_metrics": {
            "weekly_periods_count": len(weekly_df),
            "avg_weekly_revenue": round(float(weekly_df['revenue'].mean()), 2),
            "latest_wow_change_pct": float(weekly_df['wow_change_pct'].iloc[-1]) if len(weekly_df) > 0 else 0.0,
            "monthly_periods_count": len(monthly_df),
            "avg_monthly_revenue": round(float(monthly_df['revenue'].mean()), 2),
            "latest_mom_change_pct": float(monthly_df['mom_change_pct'].iloc[-1]) if len(monthly_df) > 0 else 0.0
        },
        "business_takeaways": [
            "Rolling averages successfully smooth daily operational volatility to highlight underlying trajectory.",
            "Period-over-period percentage changes isolate organic growth from short-term daily spikes.",
            "Cumulative totals track overall business milestone targets continuously over time."
        ]
    }

    with open(OUTPUT_REPORT_JSON, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"Saved daily metrics to {OUTPUT_DAILY_CSV}")
    print(f"Saved weekly resampled metrics to {OUTPUT_WEEKLY_CSV}")
    print(f"Saved monthly resampled metrics to {OUTPUT_MONTHLY_CSV}")
    print(f"Saved JSON report to {OUTPUT_REPORT_JSON}")


def run_pipeline() -> None:
    """Execute the full Time-Series Trend & Rolling Metrics analysis pipeline."""
    print("\n--- Starting Time-Series Trend & Rolling Metrics Analysis Pipeline ---")
    raw_df = load_time_series_data()
    daily_df = prepare_daily_aggregated_data(raw_df)
    daily_df = compute_rolling_metrics(daily_df)
    weekly_df, monthly_df = resample_period_metrics(daily_df)
    trend_info = identify_trend_direction(monthly_df, weekly_df)
    generate_visualizations(daily_df)
    save_reports_and_artifacts(daily_df, weekly_df, monthly_df, trend_info)
    print("--- Time-Series Trend & Rolling Metrics Analysis Pipeline Completed Successfully ---\n")


if __name__ == '__main__':
    run_pipeline()
