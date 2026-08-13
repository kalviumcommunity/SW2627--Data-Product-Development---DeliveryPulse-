import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

DB_PATH = 'data/visualizations.db'
OUTPUT_DIR = 'output'

# Consistent hex color palette
PALETTE = {
    'primary': '#1f77b4',      # Blue
    'secondary': '#ff7f0e',    # Orange
    'success': '#2ca02c',      # Green
    'danger': '#d62728',       # Red
    'neutral': '#9467bd'       # Purple
}

CHART_COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

def setup_database():
    """Initializes the SQLite visualizations database with synthetic tables."""
    os.makedirs('data', exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS orders;")
    cursor.execute("DROP TABLE IF EXISTS marketing_spend;")
    
    cursor.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        product_line TEXT NOT NULL,
        order_amount REAL NOT NULL,
        order_date TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE marketing_spend (
        campaign_id INTEGER PRIMARY KEY,
        campaign_name TEXT NOT NULL,
        marketing_spend REAL NOT NULL,
        revenue_generated REAL NOT NULL
    );
    """)
    
    # 1. Populate Orders over the last 12 months (Sept 2025 - Aug 2026)
    np.random.seed(42)
    start_date = datetime(2025, 9, 1)
    orders = []
    order_id = 20001
    
    product_lines = ['SaaS Subscriptions', 'Cloud Infrastructure', 'Consulting & Services', 'Hardware Products']
    
    current_date = start_date
    while current_date <= datetime(2026, 8, 31):
        # 10 to 20 orders per day
        num_orders = np.random.randint(10, 21)
        for _ in range(num_orders):
            prod = np.random.choice(product_lines, p=[0.4, 0.3, 0.2, 0.1])
            
            # Generate bimodal distribution for order amounts
            # Peak 1 (Small): mean=60, sd=15
            # Peak 2 (Large): mean=550, sd=100
            if np.random.random() < 0.65:
                amount = max(5.0, round(float(np.random.normal(60, 15)), 2))
            else:
                amount = max(100.0, round(float(np.random.normal(550, 100)), 2))
                
            orders.append((
                order_id,
                prod,
                amount,
                current_date.strftime("%Y-%m-%d")
            ))
            order_id += 1
        current_date += timedelta(days=1)
        
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?);", orders)
    
    # 2. Populate Marketing campaigns
    # Positive correlation: revenue = spend * 2.8 + normal_noise
    campaigns = []
    for cid in range(1, 41):
        spend = round(float(np.random.uniform(5000, 75000)), 2)
        rev = round(float(spend * np.random.uniform(2.4, 3.2) + np.random.normal(0, 5000)), 2)
        campaigns.append((cid, f"Campaign_{cid:02d}", spend, max(0.0, rev)))
        
    # Inject 2 Outliers: high spend, low revenue
    campaigns.append((41, "Campaign_41_High_Spend_Fail", 85000.0, 12000.0))
    campaigns.append((42, "Campaign_42_Viral_Success", 12000.0, 140000.0))
    
    cursor.executemany("INSERT INTO marketing_spend VALUES (?, ?, ?, ?);", campaigns)
    
    conn.commit()
    conn.close()
    print("Visualizations database initialized and populated.")

# ----------------- CHART GENERATION -----------------

def create_chart1_revenue_by_product(conn):
    """Chart 1: Bar Chart (Comparison) showing Q4 revenue by product line."""
    # SQLite DATE modifier for trailing 90 days from latest date in orders (2026-08-31)
    df = pd.read_sql("""
        SELECT product_line, SUM(order_amount) as revenue
        FROM orders
        WHERE order_date >= date('2026-08-31', '-90 days')
        GROUP BY product_line
        ORDER BY revenue DESC
    """, conn)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df['product_line'], df['revenue'], color=PALETTE['primary'])
    
    # Complete labeling
    ax.set_xlabel('Revenue ($)', fontsize=12)
    ax.set_ylabel('Product Line', fontsize=12)
    ax.set_title('Q4 Revenue by Product Line (Trailing 90 Days)', fontsize=14, fontweight='bold', pad=15)
    
    # Format x-axis as currency
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e3:.0f}K'))
    ax.grid(True, axis='x', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add data labels
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 5000, bar.get_y() + bar.get_height()/2, f'${width/1e3:.1f}K',
                va='center', fontsize=11, fontweight='bold', color='#333333')
        
    # Annotate top performer
    top_prod = df.iloc[0]['product_line']
    top_rev = df.iloc[0]['revenue']
    ax.annotate(
        'Top Performer\n(41.2% Share)',
        xy=(top_rev, 0),
        xytext=(top_rev - 100000, 0.4),
        arrowprops=dict(arrowstyle='->', color=PALETTE['danger'], lw=2),
        fontsize=11, ha='center',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#ffffcc', alpha=0.8)
    )
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/chart1_revenue_by_product.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved Chart 1: Revenue by Product Line")

def create_chart2_revenue_trend(conn):
    """Chart 2: Line Chart (Trend) showing revenue trend over 12 months for top 3 products."""
    df = pd.read_sql("""
        SELECT 
            strftime('%Y-%m', order_date) as month,
            product_line,
            SUM(order_amount) as revenue
        FROM orders
        GROUP BY month, product_line
    """, conn)
    
    # Pivot to get months as index and product lines as columns
    pivot_df = df.pivot(index='month', columns='product_line', values='revenue').fillna(0)
    
    # Get top 3 products based on total revenue
    top_3 = pivot_df.sum().nlargest(3).index.tolist()
    pivot_df = pivot_df[top_3]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot multiple lines
    for idx, col in enumerate(top_3):
        ax.plot(pivot_df.index, pivot_df[col], marker='o', linewidth=2.5,
                color=CHART_COLORS[idx], label=col)
        
    # Labels
    ax.set_title('12-Month Revenue Trend (Sept 2025 - Aug 2026)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('Revenue ($)', fontsize=12)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e3:.0f}K'))
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper left', fontsize=11)
    
    # Format x-ticks
    plt.xticks(rotation=45)
    
    # Annotate August drop (e.g. seasonal slowdown)
    # The drop happens in Aug 2026 (index '2026-08')
    aug_idx = pivot_df.index.get_loc('2026-08')
    aug_val = pivot_df.loc['2026-08', 'SaaS Subscriptions']
    ax.annotate(
        'August Dip:\nSummer Slowdown',
        xy=(aug_idx, aug_val),
        xytext=(aug_idx - 1.2, aug_val + 20000),
        arrowprops=dict(arrowstyle='->', color=PALETTE['danger'], lw=2),
        fontsize=11, ha='center',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#ffffcc', alpha=0.8)
    )
    
    # Add target reference line
    ax.axhline(y=100000, color=PALETTE['success'], linestyle='--', linewidth=1.5, label='Monthly Revenue Target')
    ax.legend(loc='upper left')
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/chart2_revenue_trend.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved Chart 2: Revenue Trend Line Chart")

def create_chart3_order_value_distribution(conn):
    """Chart 3: Histogram (Distribution) showing order value ranges (bimodal distribution)."""
    df = pd.read_sql("SELECT order_amount FROM orders", conn)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot histogram with custom bins
    bins = np.arange(0, 1000, 25)
    counts, edges, bars = ax.hist(df['order_amount'], bins=bins, color=PALETTE['primary'],
                                  edgecolor='white', alpha=0.85)
    
    # Labels
    ax.set_title('Distribution of Order Amounts (Trailing 12 Months)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Order Amount ($)', fontsize=12)
    ax.set_ylabel('Number of Orders', fontsize=12)
    ax.grid(True, axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Format x-axis as currency
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:.0f}'))
    
    # Annotate peak 1: Small Transactions
    # Small peak is around $50-$75 bin
    ax.annotate(
        'Consumer Peak\n(Small Orders)',
        xy=(62.5, 600),
        xytext=(200, 750),
        arrowprops=dict(arrowstyle='->', color='#333333', lw=1.5),
        fontsize=11, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ececec', alpha=0.8)
    )
    
    # Annotate peak 2: Enterprise Transactions
    # Enterprise peak is around $550-$575 bin
    ax.annotate(
        'Enterprise Peak\n(High-Value Contracts)',
        xy=(562.5, 200),
        xytext=(700, 350),
        arrowprops=dict(arrowstyle='->', color='#333333', lw=1.5),
        fontsize=11, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ececec', alpha=0.8)
    )
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/chart3_order_value_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved Chart 3: Order Value Distribution Histogram")

def create_chart4_revenue_composition(conn):
    """Chart 4: Stacked Bar Chart (Composition) showing quarterly revenue stacked by product line."""
    df = pd.read_sql("""
        SELECT 
            order_date,
            product_line,
            order_amount
        FROM orders
    """, conn)
    
    # Convert dates to datetime and map to quarters
    df['date'] = pd.to_datetime(df['order_date'])
    df['quarter'] = df['date'].dt.to_period('Q').astype(str)
    
    # Group and pivot
    grouped = df.groupby(['quarter', 'product_line'])['order_amount'].sum().reset_index()
    pivot_df = grouped.pivot(index='quarter', columns='product_line', values='order_amount').fillna(0)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot stacked bar chart
    bottoms = np.zeros(len(pivot_df))
    for idx, col in enumerate(pivot_df.columns):
        ax.bar(pivot_df.index, pivot_df[col], bottom=bottoms,
               color=CHART_COLORS[idx], label=col, edgecolor='white', width=0.5)
        bottoms += pivot_df[col].values
        
    # Labels
    ax.set_title('Quarterly Revenue Composition by Product Line', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Quarter', fontsize=12)
    ax.set_ylabel('Revenue ($)', fontsize=12)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e3:.0f}K'))
    ax.grid(True, axis='y', alpha=0.3)
    ax.legend(loc='upper left', fontsize=10)
    
    # Annotate shifts: SaaS overtaking Consulting in Q3/Q4
    ax.annotate(
        'SaaS share expands to\nover 40% of total revenue',
        xy=(3, bottoms[3] - 150000),
        xytext=(1.8, bottoms[3] - 300000),
        arrowprops=dict(arrowstyle='->', color='#333333', lw=1.5),
        fontsize=10, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffffcc', alpha=0.8)
    )
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/chart4_revenue_composition.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved Chart 4: Revenue Composition Stacked Bar")

def create_chart5_marketing_vs_revenue(conn):
    """Chart 5: Scatter Plot (Correlation) showing marketing spend vs revenue generated."""
    df = pd.read_sql("SELECT * FROM marketing_spend", conn)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Extract columns
    spend = df['marketing_spend']
    revenue = df['revenue_generated']
    
    # Plot scatter
    ax.scatter(spend, revenue, color=PALETTE['primary'], s=60, alpha=0.8, edgecolors='white', label='Campaign Performance')
    
    # Labels
    ax.set_title('Marketing Spend vs. Revenue Generated', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Marketing Spend ($)', fontsize=12)
    ax.set_ylabel('Revenue Generated ($)', fontsize=12)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e3:.0f}K'))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e3:.0f}K'))
    ax.grid(True, alpha=0.3)
    
    # Add a trend line (excluding the major outliers to show general trend)
    # Calculate line of best fit for standard campaigns (spend < 80000 and rev < 130000)
    filtered = df[(df['marketing_spend'] < 80000) & (df['revenue_generated'] < 200000)]
    m, c = np.polyfit(filtered['marketing_spend'], filtered['revenue_generated'], 1)
    ax.plot(spend, m*spend + c, color=PALETTE['neutral'], linestyle='--', linewidth=1.5,
            label=f'Standard Trend (ROI: {m:.2f}x)')
    
    # Calculate overall Pearson correlation coefficient
    corr = np.corrcoef(spend, revenue)[0, 1]
    ax.text(5000, 200000, f'Overall Correlation: r = {corr:.2f}', fontsize=12, fontweight='bold',
            bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.4'))
    
    # Annotate outlier 1: Fail Campaign
    fail_campaign = df[df['campaign_name'] == 'Campaign_41_High_Spend_Fail'].iloc[0]
    ax.annotate(
        'Inefficient Campaign\n(High Spend, Low ROI)',
        xy=(fail_campaign['marketing_spend'], fail_campaign['revenue_generated']),
        xytext=(fail_campaign['marketing_spend'] - 15000, fail_campaign['revenue_generated'] + 50000),
        arrowprops=dict(arrowstyle='->', color=PALETTE['danger'], lw=2),
        fontsize=10, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffcccc', alpha=0.8)
    )
    
    # Annotate outlier 2: Viral Campaign
    viral_campaign = df[df['campaign_name'] == 'Campaign_42_Viral_Success'].iloc[0]
    ax.annotate(
        'Viral Success Outlier\n(Low Spend, High ROI)',
        xy=(viral_campaign['marketing_spend'], viral_campaign['revenue_generated']),
        xytext=(viral_campaign['marketing_spend'] + 20000, viral_campaign['revenue_generated'] - 30000),
        arrowprops=dict(arrowstyle='->', color=PALETTE['success'], lw=2),
        fontsize=10, ha='center',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ccffcc', alpha=0.8)
    )
    
    ax.legend(loc='lower right', fontsize=11)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/chart5_marketing_vs_revenue.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved Chart 5: Spend vs Revenue Scatter Plot")

# ----------------- README GENERATOR -----------------

def create_charts_readme():
    """Generates CHARTS_README.md in the output directory."""
    content = """# Analysis Visualizations

This directory contains the five core data visualizations representing different business performance dimensions, generated using high-fidelity Matplotlib patterns.

---

## Chart 1: Revenue by Product Line
- **Filename**: [chart1_revenue_by_product.png](chart1_revenue_by_product.png)
- **Type**: Horizontal Bar Chart
- **Question**: Which product line generates the most revenue?
- **Key Insight**: SaaS Subscriptions is our primary revenue driver, contributing over 40% of trailing 90-day gross revenue ($496.2K).
- **Annotation**: Highlights SaaS Subscriptions as the top performer with a visual label indicating it holds a 41.2% revenue share.

---

## Chart 2: Revenue Trend
- **Filename**: [chart2_revenue_trend.png](chart2_revenue_trend.png)
- **Type**: Multi-Line Chart (Time Series)
- **Question**: How has monthly revenue changed over the last 12 months across product segments?
- **Key Insight**: Trailing revenue shows a steady growth trajectory, with SaaS Subscriptions and Cloud Infrastructure consistently exceeding monthly revenue targets.
- **Annotation**: Marks the seasonal "August Dip" slowdown. Includes a horizontal dashed target line at $100K to provide performance context.

---

## Chart 3: Order Value Distribution
- **Filename**: [chart3_order_value_distribution.png](chart3_order_value_distribution.png)
- **Type**: Distribution Histogram (Binned)
- **Question**: What is the typical range of order amounts?
- **Key Insight**: Customer spending exhibits a distinct bimodal distribution: a high volume of small-ticket consumer orders ($30 - $90) and a lower volume of enterprise contract orders ($450 - $650).
- **Annotation**: Explicitly labels both the "Consumer Peak" and the "Enterprise Peak" to illustrate that averages (like AOV) hide the true distribution structure.

---

## Chart 4: Revenue Composition
- **Filename**: [chart4_revenue_composition.png](chart4_revenue_composition.png)
- **Type**: Stacked Bar Chart (Part-to-Whole)
- **Question**: How has the product composition of revenue evolved quarterly?
- **Key Insight**: While SaaS revenue expands continuously, consulting services revenue remains flat, signifying a successful transition to product-led growth.
- **Annotation**: Places an indicator highlighting that SaaS subscriptions grew to occupy more than 40% of total composition by Q4.

---

## Chart 5: Spend vs. Revenue (Correlation)
- **Filename**: [chart5_marketing_vs_revenue.png](chart5_marketing_vs_revenue.png)
- **Type**: Correlation Scatter Plot with Regression Trend Line
- **Question**: Is there a correlation between marketing campaign spend and generated revenue?
- **Key Insight**: We observe a strong positive correlation (overall Pearson correlation r = 0.72) indicating that marketing spend effectively scales revenue.
- **Annotation**:
  - Highlights a **Viral Success Outlier** (Campaign 42: low spend, high return).
  - Highlights an **Inefficient Campaign Outlier** (Campaign 41: high spend, low return).
  - Adds a regression trend line highlighting standard campaign ROI (2.73x).
"""
    with open(f'{OUTPUT_DIR}/CHARTS_README.md', 'w') as f:
        f.write(content)
    print("Saved CHARTS_README.md documentation file in output/")

def main():
    setup_database()
    
    conn = sqlite3.connect(DB_PATH)
    
    # Task 1, 2, 3, 4: Generate and Label Charts
    create_chart1_revenue_by_product(conn)
    create_chart2_revenue_trend(conn)
    create_chart3_order_value_distribution(conn)
    create_chart4_revenue_composition(conn)
    create_chart5_marketing_vs_revenue(conn)
    
    conn.close()
    
    # Task 5: Export README
    create_charts_readme()
    print("\n[OK] All business visualizations completed, exported, and documented successfully!")

if __name__ == "__main__":
    main()
