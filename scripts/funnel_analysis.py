import os
import random
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def generate_funnel_data():
    """
    Generates a synthetic dataset of 10,000 users progressing through a signup funnel.
    The funnel stages and target counts are:
    1. Sign Up (10,000)
    2. Email Entered (8,000)
    3. Password Created (6,000)
    4. Email Verified (5,000)
    5. Payment Added (4,000)
    6. First Purchase (2,000)
    """
    random.seed(42)
    np.random.seed(42)
    
    n_users = 10000
    # Create the max stage reached by each user (sequential progression)
    # Stage 1: Completed 'Sign Up' only (2000 users drop off before entering email)
    # Stage 2: Completed 'Email Entered' only (2000 users drop off before creating password)
    # Stage 3: Completed 'Password Created' only (1000 users drop off before verifying email)
    # Stage 4: Completed 'Email Verified' only (1000 users drop off before adding payment)
    # Stage 5: Completed 'Payment Added' only (2000 users drop off before making first purchase)
    # Stage 6: Completed 'First Purchase' (2000 users complete the entire funnel)
    max_stages = (
        [1] * 2000 +
        [2] * 2000 +
        [3] * 1000 +
        [4] * 1000 +
        [5] * 2000 +
        [6] * 2000
    )
    
    random.shuffle(max_stages)
    
    data = []
    for i, max_stage in enumerate(max_stages):
        data.append({
            'user_id': f"USR_{i+1:05d}",
            'signup_completed': 1 if max_stage >= 1 else 0,
            'email_entered': 1 if max_stage >= 2 else 0,
            'password_created': 1 if max_stage >= 3 else 0,
            'email_verified': 1 if max_stage >= 4 else 0,
            'payment_added': 1 if max_stage >= 5 else 0,
            'first_purchase': 1 if max_stage >= 6 else 0
        })
        
    df = pd.DataFrame(data)
    
    # Save the synthetic dataset
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/funnel_data.csv', index=False)
    print("Synthetic funnel data successfully saved to 'data/funnel_data.csv'.")
    return df

def run_funnel_analysis(df):
    """
    Computes funnel statistics, drop-offs, and business impacts.
    """
    # Task 1: Define Funnel Stages and Count Users
    stage1_signup = len(df[df['signup_completed'] == 1])
    stage2_email = len(df[df['email_entered'] == 1])
    stage3_password = len(df[df['password_created'] == 1])
    stage4_verified = len(df[df['email_verified'] == 1])
    stage5_payment = len(df[df['payment_added'] == 1])
    stage6_purchase = len(df[df['first_purchase'] == 1])

    stages = {
        'Sign Up': stage1_signup,
        'Email Entered': stage2_email,
        'Password Created': stage3_password,
        'Email Verified': stage4_verified,
        'Payment Added': stage5_payment,
        'First Purchase': stage6_purchase
    }
    
    print("\n--- Task 1: Funnel Stages & User Counts ---")
    for stage, count in stages.items():
        print(f"{stage}: {count:,} users")
        
    # Task 2: Compute Drop-Off Rate Between Stages
    stage_list = list(stages.values())
    stage_names = list(stages.keys())
    
    drop_off = []
    for i in range(len(stage_list) - 1):
        users_before = stage_list[i]
        users_after = stage_list[i+1]
        users_lost = users_before - users_after
        drop_pct = (users_lost / users_before) * 100
        completion_pct = (users_after / users_before) * 100
        
        drop_off.append({
            'from_stage': stage_names[i],
            'to_stage': stage_names[i+1],
            'users_before': users_before,
            'users_after': users_after,
            'users_lost': users_lost,
            'completion_rate': completion_pct,
            'drop_rate': drop_pct
        })
        
    funnel_df = pd.DataFrame(drop_off)
    
    print("\n--- Task 2: Drop-Off Rate Between Stages ---")
    print(funnel_df.to_string(index=False, formatters={
        'completion_rate': '{:.1f}%'.format,
        'drop_rate': '{:.1f}%'.format
    }))
    
    # Identify the highest drop-off rate
    highest_drop_rate_idx = funnel_df['drop_rate'].idxmax()
    highest_drop_rate_row = funnel_df.loc[highest_drop_rate_idx]
    
    # Identify highest absolute users lost
    highest_users_lost_idx = funnel_df['users_lost'].idxmax()
    highest_users_lost_row = funnel_df.loc[highest_users_lost_idx]
    
    print(f"\nHighest Drop-Off Rate: {highest_drop_rate_row['from_stage']} -> {highest_drop_rate_row['to_stage']} "
          f"({highest_drop_rate_row['drop_rate']:.1f}% drop-off, {highest_drop_rate_row['users_lost']:,} users lost)")
    
    # Task 3: Visualize Funnel
    os.makedirs('output', exist_ok=True)
    visualize_funnel(stages, 'output/funnel_chart.png')
    
    # Task 4: Calculate Business Impact of Each Drop-Off
    # Assign revenue value (LTV) per customer completing the funnel
    revenue_per_customer = 100
    
    impact_analysis = []
    for idx, row in funnel_df.iterrows():
        users_lost = row['users_lost']
        # Absolute direct revenue lost because they didn't convert
        direct_revenue_lost = users_lost * revenue_per_customer
        
        # Calculate downstream yield of recovering 10% of users at this stage
        # To find final conversion yield, we must calculate the compound completion rate of all subsequent stages
        subsequent_stages_rate = 1.0
        for next_idx in range(idx, len(funnel_df)):
            subsequent_stages_rate *= (funnel_df.loc[next_idx, 'users_after'] / funnel_df.loc[next_idx, 'users_before'])
            
        additional_purchases = int(users_lost * 0.1 * subsequent_stages_rate)
        revenue_recovery_yield = additional_purchases * revenue_per_customer
        
        impact_analysis.append({
            'drop_point': f"{row['from_stage']} -> {row['to_stage']}",
            'users_lost': users_lost,
            'direct_revenue_impact': direct_revenue_lost,
            'recovery_yield_10pct': revenue_recovery_yield,
            'priority': 'HIGH' if direct_revenue_lost >= 200000 else 'MEDIUM'
        })
        
    impact_df = pd.DataFrame(impact_analysis)
    
    print("\n--- Task 4: Business Impact Analysis (Sorted by Direct Revenue Lost) ---")
    print(impact_df.sort_values('users_lost', ascending=False).to_string(index=False, formatters={
        'direct_revenue_impact': '${:,.0f}'.format,
        'recovery_yield_10pct': '${:,.0f}'.format
    }))
    
    # Task 5: Actionable Recommendation
    highest_impact_row = impact_df.loc[impact_df['direct_revenue_impact'].idxmax()]
    
    # Calculate recovery yields for explanation:
    # Recovering 10% of Payment Added -> First Purchase: 200 users * 100% = 200 users * $100 = $20,000
    # Recovering 10% of Sign Up -> Email Entered: 200 users * 20% total funnel remaining = 40 users * $100 = $4,000
    # Recovering 10% of Email Entered -> Password Created: 200 users * 25% remaining = 50 users * $100 = $5,000
    
    recommendation_text = f"""================================================================================
FUNNEL OPTIMIZATION REPORT & ACTIONABLE RECOMMENDATIONS
================================================================================

1. EXECUTIVE SUMMARY & IDENTIFIED BOTTLENECK
--------------------------------------------------------------------------------
A thorough analysis of our 6-stage user signup funnel reveals a final conversion rate of 20.0% (2,000 out of 10,000 initial signups). While there are multiple leaks, the single highest-priority stage to optimize is:

   CRITICAL BOTTLENECK: Payment Added -> First Purchase

   Metrics for this stage:
   - Users entering stage: 4,000
   - Users completing stage: 2,000
   - Absolute Users Lost: 2,000
   - Drop-Off Rate: 50.0% (Highest drop-off rate in the entire funnel)
   - Direct Revenue Impact: $200,000 (Based on a Customer LTV of $100)

Why this is the primary bottleneck:
- Tied for the highest absolute users lost (2,000 users).
- By far the highest percentage drop-off rate (50.0%) in the funnel.
- It represents the "last mile" of the funnel. Recovering a user here has a 100% yield since they immediately purchase. An upstream recovery (e.g. Sign Up -> Email Entered) is subject to further downstream leaks, resulting in a much lower final yield.

2. ROOT CAUSE HYPOTHESES (Why are users dropping off?)
--------------------------------------------------------------------------------
* Hypothesis A (Checkout Friction): The checkout flow contains too many steps or fields, causing users to abandon their purchase at the final moment.
* Hypothesis B (Unexpected Costs): Hidden fees, taxes, or shipping charges are displayed for the first time on the final purchase screen.
* Hypothesis C (Payment Trust / Security): Lack of trusted badge icons or payment options (e.g. Apple Pay, PayPal) makes users hesitant to complete the transaction.
* Hypothesis D (Lack of Immediate Value/Incentive): Users don't feel a sense of urgency or lack a compelling first-purchase discount/promo code.

3. RECOMMENDED ACTION PLAN
--------------------------------------------------------------------------------
1. Implement a 1-click checkout option and integrate express digital wallets (PayPal, Apple Pay, Google Pay).
2. Launch a promotional trigger: If a user adds a payment method but doesn't purchase within 10 minutes, send a push notification/email offering a 10% discount on their first order.
3. Conduct A/B testing: Test a simplified checkout screen (Treatment) vs. the current checkout screen (Control).
4. Run user session recordings (e.g., Hotjar) on the checkout page to detect UI bugs or rage-clicks.

4. ESTIMATED BUSINESS VALUE
--------------------------------------------------------------------------------
If we improve the Payment Added -> First Purchase completion rate by 10% (from 50.0% to 55.0%):
- Additional purchasers: 200 users (+10% of the 2,000 users currently lost)
- Additional revenue generated: $20,000 (+10% LTV recovery)
- Overall signup-to-purchase conversion rate will increase from 20.0% to 22.0%.

5. MEASURABLE SUCCESS CRITERIA
--------------------------------------------------------------------------------
- Primary Metric: Increase "Payment Added -> First Purchase" completion rate from 50% to >= 55% within 30 days of implementation.
- Secondary Metric: Reduce checkout page average session duration by 15% (indicating a faster, smoother checkout flow).
- Guardrail Metric: No decrease in the average order value (AOV) of first purchases.
================================================================================
"""
    
    print("\n--- Task 5: Actionable Recommendation ---")
    print(recommendation_text)
    
    # Save report to file (using UTF-8 encoding to preserve any formatted characters)
    with open('output/funnel_analysis.txt', 'w', encoding='utf-8') as f:
        f.write("================================================================================")
        f.write("\nFUNNEL ANALYSIS & DROP-OFF DETECTION REPORT")
        f.write("\n================================================================================\n")
        f.write("\n1. FUNNEL STAGES & USER COUNTS\n\n")
        
        # Write markdown table for stages
        f.write("| Stage | User Count |\n")
        f.write("| :--- | :--- |\n")
        for stage, count in stages.items():
            f.write(f"| {stage} | {count:,} |\n")
            
        f.write("\n\n2. DROP-OFF AND COMPLETION METRICS\n\n")
        
        # Write markdown table for drop-offs
        f.write("| From Stage | To Stage | Users Before | Users After | Users Lost | Completion Rate | Drop Rate |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
        for idx, row in funnel_df.iterrows():
            f.write(f"| {row['from_stage']} | {row['to_stage']} | {row['users_before']:,} | {row['users_after']:,} | {row['users_lost']:,} | {row['completion_rate']:.1f}% | {row['drop_rate']:.1f}% |\n")
            
        f.write("\n\n3. BUSINESS IMPACT ANALYSIS (LTV = $100)\n\n")
        
        # Write markdown table for impacts
        f.write("| Drop Point | Users Lost | Direct Revenue Impact | Recovery Yield (10%) | Priority |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")
        for idx, row in impact_df.iterrows():
            f.write(f"| {row['drop_point']} | {row['users_lost']:,} | ${row['direct_revenue_impact']:,.0f} | ${row['recovery_yield_10pct']:,.0f} | {row['priority']} |\n")
            
        f.write("\n\n")
        f.write(recommendation_text)
        
    print("Full report successfully saved to 'output/funnel_analysis.txt'.")

def visualize_funnel(stages, save_path):
    """
    Creates a premium visualization of the funnel stages and saves it.
    """
    fig, ax = plt.subplots(figsize=(12, 6.5))
    
    # Premium color palette showing progression from cool to warm (representing friction warning)
    colors = ['#1e40af', '#2563eb', '#3b82f6', '#60a5fa', '#f59e0b', '#ef4444']
    
    bars = ax.bar(stages.keys(), stages.values(), color=colors, edgecolor='none', width=0.6, alpha=0.9)
    
    # Styling and Grid
    ax.set_facecolor('#f8fafc')
    fig.patch.set_facecolor('#ffffff')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#cbd5e1')
    ax.spines['bottom'].set_color('#cbd5e1')
    
    ax.set_ylabel('Users', fontsize=12, fontweight='bold', labelpad=10, color='#1e293b')
    ax.set_xlabel('Funnel Stage', fontsize=12, fontweight='bold', labelpad=10, color='#1e293b')
    ax.set_title('User Signup & Purchase Funnel Volume\n(Starting N = 10,000 Users)', fontsize=15, fontweight='bold', pad=20, color='#0f172a')
    ax.set_ylim(0, max(stages.values()) * 1.15)
    ax.tick_params(colors='#475569', labelsize=10)
    
    # Annotate bar counts and overall conversion percentage
    total_start = list(stages.values())[0]
    for bar, (stage, count) in zip(bars, stages.items()):
        height = bar.get_height()
        pct_of_start = (count / total_start) * 100
        # Text annotation: count + % of original
        ax.text(
            bar.get_x() + bar.get_width()/2.,
            height + (max(stages.values()) * 0.02),
            f"{count:,}\n({pct_of_start:.1f}%)",
            ha='center',
            va='bottom',
            fontsize=10,
            fontweight='bold',
            color='#1e293b'
        )
        
    # Draw background grid lines
    ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cbd5e1')
    ax.set_axisbelow(True)
    
    plt.xticks(rotation=15, ha='right')
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Funnel chart successfully saved to '{save_path}'.")

if __name__ == "__main__":
    df = generate_funnel_data()
    run_funnel_analysis(df)
