from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output"

DATASET_FILE = PROCESSED_DIR / "churn_correlation_dataset.csv"
HEATMAP_FILE = OUTPUT_DIR / "correlation_heatmap.png"
REPORT_FILE = OUTPUT_DIR / "correlation_analysis_report.json"
SUMMARY_FILE = OUTPUT_DIR / "correlation_summary.csv"


def ensure_output_directories():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_churn_dataset(n_samples: int = 1000) -> pd.DataFrame:
    """Generate realistic churn and delivery SLA performance dataset."""
    np.random.seed(42)

    # Base latent factors
    customer_pain = np.random.exponential(scale=1.5, size=n_samples)
    usage_frequency = np.random.poisson(lam=12, size=n_samples)

    # Feature definitions
    engagement = (usage_frequency * 8.5 + np.random.normal(0, 5, n_samples)).round(2)
    transactions_per_month = (usage_frequency * 1.05 + np.random.normal(0, 0.5, n_samples)).round(2)
    
    # Support tickets driven directly by customer pain
    support_tickets = (customer_pain * 2.2 + np.random.poisson(lam=0.5, size=n_samples)).astype(int)
    
    # Delivery delay driven partially by pain factor
    delivery_delay_mins = (customer_pain * 5.0 + np.random.normal(15, 6, n_samples)).round(1)
    delivery_delay_mins = np.clip(delivery_delay_mins, 5, 90)

    # Financial discount metrics
    discount_depth_pct = np.random.uniform(5, 50, n_samples).round(1)
    margin_pct = (35.0 - discount_depth_pct * 0.55 + np.random.normal(0, 2, n_samples)).round(2)

    # Churn outcome probability driven primarily by underlying customer_pain & delay
    churn_logit = -2.5 + 0.9 * customer_pain + 0.04 * delivery_delay_mins - 0.08 * transactions_per_month
    churn_prob = 1 / (1 + np.exp(-churn_logit))
    churn = (np.random.rand(n_samples) < churn_prob).astype(int)

    df = pd.DataFrame({
        "engagement": engagement,
        "transactions_per_month": transactions_per_month,
        "support_tickets": support_tickets,
        "delivery_delay_mins": delivery_delay_mins,
        "discount_depth_pct": discount_depth_pct,
        "margin_pct": margin_pct,
        "churn": churn
    })

    df.to_csv(DATASET_FILE, index=False)
    return df


def task_1_compute_correlations(df: pd.DataFrame):
    """Task 1: Compute Pearson and Spearman Correlations and compare them."""
    print("=" * 65)
    print("TASK 1: COMPUTE PEARSON & SPEARMAN CORRELATION")
    print("=" * 65)

    pearson_corr = df.corr(method="pearson")
    spearman_corr = df.corr(method="spearman")

    comparison = pd.DataFrame({
        "pearson": pearson_corr["churn"],
        "spearman": spearman_corr["churn"]
    })
    
    print("Correlation with Churn (Pearson vs Spearman):")
    print(comparison.round(3))
    print()

    return pearson_corr, spearman_corr, comparison


def task_2_visualize_heatmap(pearson_corr: pd.DataFrame):
    """Task 2: Visualize Correlation Heatmap and save to file."""
    print("=" * 65)
    print("TASK 2: VISUALIZE CORRELATION HEATMAP")
    print("=" * 65)

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        pearson_corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        ax=ax
    )
    ax.set_title("Feature Correlation Matrix (Pearson)", fontsize=14, fontweight="bold", pad=12)
    plt.tight_layout()
    plt.savefig(HEATMAP_FILE, dpi=300)
    plt.close()

    print(f"Heatmap visualization saved to: {HEATMAP_FILE}\n")


def task_3_identify_strong_pairs(pearson_corr: pd.DataFrame):
    """Task 3: Identify Strongly Correlated Pairs (|r| > 0.7)."""
    print("=" * 65)
    print("TASK 3: IDENTIFY STRONGLY CORRELATED PAIRS (|r| > 0.7)")
    print("=" * 65)

    corr_flat = pearson_corr.unstack()
    # Filter pairs where |r| > 0.7 and exclude self correlation (r = 1.0)
    strong = corr_flat[corr_flat.abs() > 0.7].sort_values(ascending=False)
    
    # Exclude identical feature pairs
    strong_pairs = strong[strong.index.get_level_values(0) != strong.index.get_level_values(1)]
    
    # Remove duplicate symmetric entries (A, B) vs (B, A)
    unique_pairs = {}
    for (v1, v2), val in strong_pairs.items():
        pair_key = tuple(sorted([v1, v2]))
        if pair_key not in unique_pairs:
            unique_pairs[pair_key] = val

    sorted_unique_pairs = pd.Series(unique_pairs).sort_values(ascending=False)
    
    print("Top Strongly Correlated Feature Pairs:")
    for (v1, v2), corr_val in sorted_unique_pairs.items():
        print(f"  • {v1} <-> {v2}: r = {corr_val:.3f}")
    print()

    return sorted_unique_pairs


def task_4_business_interpretation(pearson_corr: pd.DataFrame):
    """Task 4: Reason about Correlation vs Causation for Business Insights."""
    print("=" * 65)
    print("TASK 4: BUSINESS INTERPRETATION & CAUSAL REASONING")
    print("=" * 65)

    ticket_churn_r = float(pearson_corr.loc["support_tickets", "churn"])
    eng_trans_r = float(pearson_corr.loc["engagement", "transactions_per_month"])
    disc_margin_r = float(pearson_corr.loc["discount_depth_pct", "margin_pct"])

    analysis = {
        "support_tickets <-> churn": {
            "correlation": round(ticket_churn_r, 2),
            "possible_directions": [
                "support_tickets → churn (customer gives up after contacting support)",
                "churn → support_tickets (unhappy customers contact support before leaving)",
                "customer_pain → both (underlying issue causes both)"
            ],
            "data_indicates": "Likely customer_pain is the confounder; tickets are symptom not cause",
            "action": "Focus on reducing underlying pain/delays, not restricting support ticket submissions"
        },
        "engagement <-> transactions_per_month": {
            "correlation": round(eng_trans_r, 2),
            "possible_directions": [
                "engagement → transactions_per_month (engaged users order more)",
                "transactions_per_month → engagement (frequent transactions drive engagement score)"
            ],
            "data_indicates": "Collinear features representing the same underlying customer loyalty metric",
            "action": "Select one feature for churn modeling to avoid multicollinearity"
        },
        "discount_depth_pct <-> margin_pct": {
            "correlation": round(disc_margin_r, 2),
            "possible_directions": [
                "discount_depth_pct → margin_pct (higher discounts directly reduce profit margins)"
            ],
            "data_indicates": "Direct negative causal impact on unit economics",
            "action": "Target discounts strategically to high churn-risk customers rather than blanket promotions"
        }
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(analysis, f, indent=2)

    print(json.dumps(analysis, indent=2))
    print(f"\nBusiness interpretation report saved to: {REPORT_FILE}\n")
    return analysis


def task_5_feature_selection(df: pd.DataFrame, pearson_corr: pd.DataFrame):
    """Task 5: Feature Selection Based on Correlation (Drop Redundant Features)."""
    print("=" * 65)
    print("TASK 5: FEATURE SELECTION BASED ON CORRELATION")
    print("=" * 65)

    df_features = df[["engagement", "transactions_per_month", "support_tickets", "delivery_delay_mins", "discount_depth_pct", "churn"]]
    
    print("Original Feature Set Correlations:")
    print(df_features.corr().round(2))
    print()

    # Drop redundant feature ('engagement') since it's collinear (r > 0.9) with 'transactions_per_month'
    df_selected = df_features.drop("engagement", axis=1)

    print("Post-Feature Selection Correlation Matrix (Dropped 'engagement'):")
    selected_corr = df_selected.corr().round(2)
    print(selected_corr)

    selected_corr.to_csv(SUMMARY_FILE)
    print(f"\nUpdated correlation summary saved to: {SUMMARY_FILE}\n")

    return df_selected


def main():
    ensure_output_directories()
    df = generate_churn_dataset()
    
    pearson_corr, spearman_corr, comparison = task_1_compute_correlations(df)
    task_2_visualize_heatmap(pearson_corr)
    task_3_identify_strong_pairs(pearson_corr)
    task_4_business_interpretation(pearson_corr)
    task_5_feature_selection(df, pearson_corr)
    
    print("=" * 65)
    print("ALL CORRELATION ANALYSIS TASKS COMPLETED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    main()
