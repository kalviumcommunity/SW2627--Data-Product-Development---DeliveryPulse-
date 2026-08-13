"""
Plotly interactive charts for stakeholders.

Creates several interactive HTML charts with hover tooltips, dropdown filters,
and zoom/pan interactions. Expects `DATABASE_URL` env var or a configured
SQLAlchemy engine.

Outputs saved to `output/plots/`.
"""
import os
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from sqlalchemy import create_engine


OUT_DIR = Path('output/plots')
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_engine():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        raise RuntimeError('Set DATABASE_URL environment variable')
    return create_engine(database_url)


def chart1_revenue_trend(engine=None):
    """Daily revenue trend with unified hover showing revenue and order count."""
    if engine is None:
        engine = get_engine()

    df = pd.read_sql("""
        SELECT DATE(order_date) AS date, SUM(amount) AS revenue, COUNT(*) AS order_count
        FROM orders
        GROUP BY DATE(order_date)
        ORDER BY DATE(order_date)
    """, engine)

    fig = go.Figure(data=go.Scatter(
        x=df['date'],
        y=df['revenue'],
        mode='lines+markers',
        hovertemplate='<b>%{x|%Y-%m-%d}</b><br>' +
                      'Revenue: $%{y:,.2f}<br>' +
                      'Orders: %{customdata[0]:,}<extra></extra>',
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=6),
        customdata=df[['order_count']].values
    ))

    # add a simple rolling average annotation
    df['rev_7d'] = df['revenue'].rolling(7, min_periods=1).mean()
    fig.add_trace(go.Scatter(x=df['date'], y=df['rev_7d'], mode='lines',
                             line=dict(color='#ff7f0e', width=2, dash='dash'),
                             name='7d MA'))

    fig.update_layout(
        title='Daily Revenue Trend',
        xaxis_title='Date',
        yaxis_title='Revenue ($)',
        hovermode='x unified',
        height=520
    )

    out_path = OUT_DIR / 'chart1_revenue_trend.html'
    fig.write_html(str(out_path), include_plotlyjs='cdn')
    return out_path


def chart2_product_performance(engine=None):
    """Bar chart showing revenue by product with multi-column hover (revenue, orders, avg order)."""
    if engine is None:
        engine = get_engine()

    df = pd.read_sql("""
        SELECT p.product_name,
               SUM(oi.quantity * oi.unit_price) AS revenue,
               COUNT(DISTINCT o.order_id) AS order_count,
               AVG(oi.quantity * oi.unit_price) AS avg_order_value
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY p.product_name
        ORDER BY revenue DESC
        LIMIT 50
    """, engine)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['product_name'],
        y=df['revenue'],
        marker_color='#1f77b4',
        hovertemplate=(
            '<b>%{x}</b><br>'
            'Revenue: $%{y:,.2f}<br>'
            'Orders: %{customdata[0]:,}<br>'
            'Avg order: $%{customdata[1]:,.2f}<extra></extra>'
        ),
        customdata=df[['order_count', 'avg_order_value']].values
    ))

    fig.update_layout(
        title='Revenue by Product',
        xaxis_title='Product',
        yaxis_title='Revenue ($)',
        height=600
    )

    out_path = OUT_DIR / 'chart2_product_performance.html'
    fig.write_html(str(out_path), include_plotlyjs='cdn')
    return out_path


def chart3_metric_selector():
    """Dropdown to toggle between revenue/profit/order count for example products.

    This demo uses static sample data so the dropdown works without DB.
    """
    products = ['Product A', 'Product B', 'Product C', 'Product D']
    revenue_data = [50000, 75000, 120000, 45000]
    profit_data = [15000, 22000, 35000, 10000]
    order_count = [1000, 1500, 2500, 800]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=products, y=revenue_data, name='Revenue', marker=dict(color='#1f77b4'), visible=True))
    fig.add_trace(go.Bar(x=products, y=profit_data, name='Profit', marker=dict(color='#ff7f0e'), visible=False))
    fig.add_trace(go.Bar(x=products, y=order_count, name='Order Count', marker=dict(color='#2ca02c'), visible=False))

    fig.update_layout(
        updatemenus=[dict(
            active=0,
            x=0.0,
            xanchor='left',
            y=1.15,
            yanchor='top',
            buttons=[
                dict(label='Revenue', method='update', args=[{'visible': [True, False, False]}, {'title': 'Revenue by Product'}]),
                dict(label='Profit', method='update', args=[{'visible': [False, True, False]}, {'title': 'Profit by Product'}]),
                dict(label='Order Count', method='update', args=[{'visible': [False, False, True]}, {'title': 'Order Count by Product'}])
            ]
        )],
        title='Product Performance',
        height=520
    )

    out_path = OUT_DIR / 'chart3_metric_selector.html'
    fig.write_html(str(out_path), include_plotlyjs='cdn')
    return out_path


def chart4_interactive_scatter(engine=None):
    """Scatter plot showing marketing spend vs revenue with interactions enabled."""
    if engine is None:
        engine = get_engine()

    # example: aggregate marketing spend by campaign date
    df = pd.read_sql("""
        SELECT m.campaign, m.spend AS marketing_spend, SUM(o.amount) AS revenue
        FROM marketing_spend m
        LEFT JOIN orders o ON DATE(o.order_date) = DATE(m.date)
        GROUP BY m.campaign, m.spend
        LIMIT 500
    """, engine)

    if df.empty:
        # fallback sample
        df = pd.DataFrame({
            'campaign': ['C1','C2','C3','C4'],
            'marketing_spend': [10000, 20000, 5000, 30000],
            'revenue': [70000, 120000, 25000, 160000]
        })

    fig = px.scatter(df, x='marketing_spend', y='revenue', hover_name='campaign', size='revenue', color='revenue', color_continuous_scale='Blues')
    fig.update_traces(marker=dict(opacity=0.8, line=dict(width=1, color='DarkSlateGrey')))
    fig.update_layout(title='Marketing Spend vs Revenue', xaxis_title='Marketing Spend ($)', yaxis_title='Revenue ($)', height=600)
    fig.update_layout(dragmode='zoom')

    out_path = OUT_DIR / 'chart4_marketing_vs_revenue.html'
    fig.write_html(str(out_path), include_plotlyjs='cdn')
    return out_path


def generate_all(engine=None):
    paths = []
    paths.append(chart1_revenue_trend(engine))
    paths.append(chart2_product_performance(engine))
    paths.append(chart3_metric_selector())
    paths.append(chart4_interactive_scatter(engine))
    return paths


if __name__ == '__main__':
    try:
        engine = get_engine()
    except RuntimeError:
        engine = None
    print('Generating Plotly interactive charts...')
    out = generate_all(engine)
    print('Saved:', out)
