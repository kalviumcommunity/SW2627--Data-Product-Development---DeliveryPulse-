# CHURN ANALYSIS — TECHNICAL APPENDIX

This appendix explains data sources, validation steps, detailed risk analysis, and the linkage between findings and recommendations. It is intended for technical reviewers and operations teams who want the supporting evidence.

Data sources & validation
- `user_activity` (events by user and timestamp) — used to compute active cohorts and churn; validated vs. authentication logs.  
- `orders` and revenue views — used to quantify revenue at risk; validated against finance extracts.  
- `customer_ratings` — used for satisfaction metrics; validated against survey exports.

Methodology (high level)
- Cohort definition: users active in prior month are tracked for activity in the current month.  
- Churn calculation: (prior_month_active AND not active current_month) / prior_month_active.  
- Support-response analysis: support ticket timestamps joined to user cohorts; binned by response time (<=2h, 2–24h, >24h).  
- Statistical checks: difference-in-proportion tests and sensitivity checks across segments (high-value vs. general). Details and p-values are in the charts.

Detailed Risk Analysis

Risk 1 — Revenue Loss From Churn
- What: 7% churn ≈ $2M/year.  
- Impact: Largest preventable revenue leak; reducing churn to 3% recovers ~$400K/year.  
- Action: Faster support (SLA + hires) reduces response times and materially lowers churn.

Risk 2 — High‑Value Customer Vulnerability
- What: Top accounts (> $10K/year) churn at ~15% when support is slow.  
- Impact: Losing one large account (~$500K) negates the hiring investment.  
- Action: Dedicated routing for high‑value accounts; monitoring and executive alerts.

Risk 3 — Competitive Disadvantage
- What: Competitors with stronger SLA adherence are winning conversions.  
- Impact: Long‑term market share decline; reacquisition costs >5x retention costs.  
- Action: Publicize SLA improvements and protect priority accounts.

Risk 4 — Operational Burnout
- What: Rising ticket volumes (+40% YoY) with longer response times indicate overload.  
- Impact: Quality and morale decline may increase attrition and customer issues.  
- Action: Staff additions + operational changes to distribute load.

Recommendation mapping (finding → recommendation)
- Support speed impacts churn → Hire 2 engineers; SLA target <2h.  
- High‑value churn concentrated → Dedicated support lane and routing rules.  
- Team burnout observed → Hire to reduce per‑person load and improve quality.

Appendix contents (attached in repository)
- 20+ charts: response time vs. churn, cohort retention curves, high‑value segment analysis, ticket volume trends.  
- Statistical test outputs and sensitivity analyses.  
- SQL scripts used to compute cohorts and charts are available in `scripts/validation`.
