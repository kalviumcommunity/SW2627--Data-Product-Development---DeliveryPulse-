import json
from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False

# Define paths
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / 'data' / 'raw'
OUTPUT_DIR = BASE_DIR / 'output'

RAW_DATA_FILE = RAW_DIR / 'customer_segmentation_raw.csv'
OUTPUT_HEATMAP_PNG = OUTPUT_DIR / 'segment_heatmap.png'
OUTPUT_METRICS_CSV = OUTPUT_DIR / 'segment_metrics.csv'
OUTPUT_SUMMARY_CSV = OUTPUT_DIR / 'segment_summary_ranked.csv'
OUTPUT_REPORT_JSON = OUTPUT_DIR / 'segment_summary_report.json'


def _ensure_output_folder() -> None:
    """Ensure output and raw data directories exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_sample_customer_dataset(n_samples: int = 1000) -> pd.DataFrame:
    """Generate sample customer segmentation dataset matching scenario distribution."""
    _ensure_output_folder()
    np.random.seed(42)

    # Segment probabilities: Enterprise (5%), SMB (40%), Startup (55%)
    segments = ['Enterprise', 'SMB', 'Startup']
    probs = [0.05, 0.40, 0.55]
    customer_types = np.random.choice(segments, size=n_samples, p=probs)

    data = []
    for i, ctype in enumerate(customer_types):
        cid = 1000 + i
        if ctype == 'Enterprise':
            ltv = np.random.normal(150000, 15000)
            churn = 1 if np.random.random() < 0.01 else 0
            tickets = max(1.0, np.random.normal(8.5, 2.0))
            retention = max(100.0, np.random.normal(730, 90))
        elif ctype == 'SMB':
            ltv = np.random.normal(8000, 1200)
            churn = 1 if np.random.random() < 0.12 else 0
            tickets = max(0.5, np.random.normal(4.2, 1.5))
            retention = max(30.0, np.random.normal(320, 60))
        else:  # Startup
            ltv = np.random.normal(2000, 400)
            churn = 1 if np.random.random() < 0.08 else 0
            tickets = max(0.0, np.random.normal(1.8, 1.0))
            retention = max(10.0, np.random.normal(180, 45))

        data.append({
            'customer_id': cid,
            'customer_type': ctype,
            'lifetime_value': round(ltv, 2),
            'churn': churn,
            'support_tickets': round(tickets, 1),
            'retention_days': round(retention, 1)
        })

    df = pd.DataFrame(data)
    df.to_csv(RAW_DATA_FILE, index=False)
    print(f"Generated sample customer dataset with {len(df)} records saved to {RAW_DATA_FILE}")
    return df


def load_dataset() -> pd.DataFrame:
    """Load or generate dataset for customer segmentation analysis."""
    if RAW_DATA_FILE.exists():
        df = pd.read_csv(RAW_DATA_FILE)
        print(f"Loaded existing dataset from {RAW_DATA_FILE}: {len(df)} rows")
        return df
    return generate_sample_customer_dataset()


def task1_define_segments_and_compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Task 1: Define Segments and Compute Metrics (4+ metrics per segment & count)."""
    print("\n--- Task 1: Define Segments and Compute Metrics ---")
    segment_metrics = df.groupby('customer_type').agg({
        'lifetime_value': 'mean',
        'churn': 'mean',
        'support_tickets': 'mean',
        'retention_days': 'mean',
        'customer_id': 'count'
    })

    segment_metrics.columns = ['avg_ltv', 'churn_rate', 'avg_tickets', 'avg_retention', 'count']
    print(segment_metrics)
    return segment_metrics


def task2_summary_statistics_table(segment_metrics: pd.DataFrame) -> pd.DataFrame:
    """Task 2: Summary Statistics Table with Rankings & Readability Formatting."""
    print("\n--- Task 2: Summary Statistics Table ---")
    segment_summary = segment_metrics.copy()
    segment_summary['ltv_rank'] = segment_summary['avg_ltv'].rank(ascending=False).astype(int)
    segment_summary['churn_rank'] = segment_summary['churn_rate'].rank(ascending=True).astype(int)

    print("Unformatted Summary Table with Rankings:")
    print(segment_summary[['avg_ltv', 'ltv_rank', 'churn_rate', 'churn_rank']])

    # Readability Formatted Table
    formatted_summary = segment_summary.copy()
    formatted_summary['avg_ltv_str'] = formatted_summary['avg_ltv'].apply(lambda x: f"${x:,.2f}")
    formatted_summary['churn_rate_str'] = formatted_summary['churn_rate'].apply(lambda x: f"{x:.1%}")
    formatted_summary['avg_tickets_str'] = formatted_summary['avg_tickets'].apply(lambda x: f"{x:.1f}")
    formatted_summary['avg_retention_str'] = formatted_summary['avg_retention'].apply(lambda x: f"{x:.1f} days")

    print("\nFormatted Summary Statistics Table:")
    print(formatted_summary[['avg_ltv_str', 'ltv_rank', 'churn_rate_str', 'churn_rank', 'avg_tickets_str', 'avg_retention_str', 'count']])
    return segment_summary


def task3_visual_comparison(segment_metrics: pd.DataFrame) -> None:
    """Task 3: Visual Comparison Heatmap across metrics."""
    print("\n--- Task 3: Visual Comparison Heatmap ---")
    plt.figure(figsize=(10, 6))

    plot_data = segment_metrics[['avg_ltv', 'churn_rate', 'avg_tickets']].copy()

    if HAS_SEABORN:
        sns.heatmap(
            plot_data,
            annot=True,
            fmt='.2f',
            cmap='RdYlGn',
            cbar_kws={'label': 'Value'},
            linewidths=1.0,
            linecolor='white'
        )
    else:
        # Normalize columns to 0-1 for color mapping in matplotlib imshow
        norm_data = plot_data.copy()
        for col in norm_data.columns:
            min_val = norm_data[col].min()
            max_val = norm_data[col].max()
            if max_val != min_val:
                norm_data[col] = (norm_data[col] - min_val) / (max_val - min_val)
            else:
                norm_data[col] = 0.5

        plt.imshow(norm_data.values, cmap='RdYlGn', aspect='auto')
        plt.colorbar(label='Normalized Metric Score')

        plt.xticks(range(len(plot_data.columns)), plot_data.columns, fontsize=11, fontweight='semibold')
        plt.yticks(range(len(plot_data.index)), plot_data.index, fontsize=11, fontweight='semibold')

        for i in range(len(plot_data.index)):
            for j in range(len(plot_data.columns)):
                val = plot_data.iloc[i, j]
                formatted_val = f"${val:,.0f}" if 'ltv' in plot_data.columns[j] else (f"{val:.1%}" if 'churn' in plot_data.columns[j] else f"{val:.1f}")
                plt.text(j, i, formatted_val, ha='center', va='center', color='black', fontweight='bold')

    plt.title('Segment Comparison Heatmap', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    plt.savefig(OUTPUT_HEATMAP_PNG, dpi=300)
    plt.close()
    print(f"Saved visual comparison heatmap to {OUTPUT_HEATMAP_PNG}")


def task4_top_and_bottom_performer_analysis(segment_metrics: pd.DataFrame) -> str:
    """Task 4: Top and Bottom Performer Analysis."""
    print("\n--- Task 4: Top and Bottom Performer Analysis ---")

    # Highest value segment
    top_segment = segment_metrics['avg_ltv'].idxmax()
    top_value = segment_metrics.loc[top_segment, 'avg_ltv']

    # Highest churn segment
    high_churn = segment_metrics['churn_rate'].idxmax()

    insights = f"""
HIGHEST VALUE: {top_segment} = ${top_value:,.0f}
HIGHEST CHURN: {high_churn} = {segment_metrics.loc[high_churn, 'churn_rate']:.1%}
BEST RETENTION: {segment_metrics['avg_retention'].idxmax()}
"""
    print(insights)
    return insights


def task5_business_facing_insights() -> str:
    """Task 5: Business-Facing Insights Strategy Summary."""
    print("--- Task 5: Business-Facing Insights ---")
    business_summary = """
SEGMENT STRATEGY SUMMARY:

Enterprise (5% of base, $150k LTV, 1% churn):
- Highest value, lowest churn
- Action: Maintain premium support, retention focus

SMB (40% of base, $8k LTV, 12% churn):
- Middle value, high churn risk
- Action: Improve onboarding, cheaper support tier

Startup (55% of base, $2k LTV, 8% churn):
- Lowest value, moderate churn
- Action: Self-service, education-focused
"""
    print(business_summary)
    return business_summary


def save_reports(
    segment_metrics: pd.DataFrame,
    segment_summary: pd.DataFrame,
    insights_str: str,
    business_str: str
) -> None:
    """Export summary datasets and JSON report."""
    _ensure_output_folder()
    segment_metrics.to_csv(OUTPUT_METRICS_CSV)
    segment_summary.to_csv(OUTPUT_SUMMARY_CSV)

    report_data = {
        "segment_metrics": segment_metrics.to_dict(orient='index'),
        "rankings": segment_summary[['ltv_rank', 'churn_rank']].to_dict(orient='index'),
        "top_bottom_performer_insights": insights_str.strip(),
        "business_strategy_summary": business_str.strip()
    }

    with open(OUTPUT_REPORT_JSON, 'w') as f:
        json.dump(report_data, f, indent=2)

    print(f"Saved segment metrics to {OUTPUT_METRICS_CSV}")
    print(f"Saved summary rankings to {OUTPUT_SUMMARY_CSV}")
    print(f"Saved report JSON to {OUTPUT_REPORT_JSON}")


def run_pipeline() -> None:
    """Execute complete Customer Segmentation & Churn Analysis pipeline."""
    print("=========================================================================")
    print("  DeliveryPulse - Customer Segmentation & Churn Analysis Pipeline  ")
    print("=========================================================================")
    df = load_dataset()

    # Task 1
    segment_metrics = task1_define_segments_and_compute_metrics(df)

    # Task 2
    segment_summary = task2_summary_statistics_table(segment_metrics)

    # Task 3
    task3_visual_comparison(segment_metrics)

    # Task 4
    insights_str = task4_top_and_bottom_performer_analysis(segment_metrics)

    # Task 5
    business_str = task5_business_facing_insights()

    # Export artifacts
    save_reports(segment_metrics, segment_summary, insights_str, business_str)
    print("\nCustomer Segmentation Analysis Pipeline Completed Successfully!\n")


if __name__ == '__main__':
    run_pipeline()
