# Clean Data Layer Naming Conventions

This documentation outlines the architectural guidelines and naming standards for the database metric definitions.

---

## 🗄️ SQL Views
- **Prefix**: `vw_`
- **Pattern**: `vw_[business_entity]_[metric]`
- **Rule**: All common business metrics, filters, and logical transformations must be encapsulated inside a view. No dashboard or notebook should query raw tables directly.
- **Applied Views**:
  - `vw_active_customers` - Customer-level active status, order count, and revenue metrics.
  - `vw_product_performance` - Product-level order count, average order value, and gross revenue metrics.

---

## 📊 Pre-Aggregated Tables
- **Prefix**: `agg_`
- **Pattern**: `agg_[grain]_[subject]`
- **Rule**: High-volume tables must be pre-aggregated to preserve query performance. Dashboards must scan aggregated summary tables rather than executing raw queries on the fly.
- **Applied Tables**:
  - `agg_daily_metrics` - Daily pre-aggregated metrics.

---

## 📋 Columns in Aggregated Tables
- **Timestamp Tracking**: Must always include `created_at` or `updated_at` indicating the exact timestamp of execution.
- **Validation Counts**: Must always include a `row_count` column showing how many raw records were summarized to allow source-target count audits.
- **Grain Classification**: Must specify the date/time grain column (`aggregation_date`, `hour`, or `customer_id`) as the primary partition.

---

## 💡 Strategic Benefits
- **Clear Object Types**: Developers instantly know if an object stores logic (`vw_`) or pre-computed physical rows (`agg_`).
- **Zero Metric Drift**: Key business KPIs are computed exactly once in a single query file, guaranteeing alignment between sales, marketing, and success teams.
- **Sub-Second Latencies**: Aggregated summaries store final metrics, reducing load latency from minutes to milliseconds.
