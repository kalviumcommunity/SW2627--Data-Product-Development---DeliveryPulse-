import os
import sys
import re
import time
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import schedule
from fpdf import FPDF

# Ensure output folder exists
os.makedirs('output', exist_ok=True)

def markdown_to_html(md_text):
    """Converts a subset of markdown text into clean HTML."""
    html = md_text
    # Headers
    html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    # Bullet points
    html = re.sub(r'^- (.*?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    # Paragraphs (split by double newlines)
    paragraphs = html.split('\n\n')
    formatted = []
    for p in paragraphs:
        p_strip = p.strip()
        if not p_strip:
            continue
        if p_strip.startswith('<h') or p_strip.startswith('<li>'):
            formatted.append(p_strip)
        else:
            formatted.append(f"<p>{p_strip}</p>")
    return '\n'.join(formatted)

class PDFReport(FPDF):
    """FPDF subclass for compiling consistent, styled PDF documents."""
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.set_text_color(31, 119, 180)  # Primary blue color theme
        self.cell(0, 10, 'Executive Performance Report', 0, 1, 'C')
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(127, 127, 127)  # Neutral grey
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def compile_pdf(summary_text, pdf_path):
    """Compiles markdown summary text into a clean PDF using fpdf2."""
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('helvetica', '', 11)
    pdf.set_text_color(51, 51, 51)  # Dark grey text
    
    # Process text line by line
    for line in summary_text.split('\n'):
        line = line.strip()
        if not line:
            pdf.ln(4)
            continue
        if line.startswith('## '):
            pdf.ln(2)
            pdf.set_font('helvetica', 'B', 13)
            pdf.set_text_color(31, 119, 180)  # Primary blue
            pdf.cell(0, 8, line[3:], 0, 1)
            pdf.set_font('helvetica', '', 11)
            pdf.set_text_color(51, 51, 51)
        elif line.startswith('# '):
            pdf.ln(4)
            pdf.set_font('helvetica', 'B', 15)
            pdf.set_text_color(31, 119, 180)  # Primary blue
            pdf.cell(0, 10, line[2:], 0, 1)
            pdf.set_font('helvetica', '', 11)
            pdf.set_text_color(51, 51, 51)
        elif line.startswith('- '):
            pdf.cell(5)
            # Use bullet character or dash
            pdf.cell(0, 6, f"- {line[2:]}", 0, 1)
        else:
            pdf.multi_cell(0, 6, line)
            
    pdf.output(pdf_path)

def export_analysis(df, summary_text, charts_dict, output_dir):
    """
    Export analysis in three formats: CSV, PDF, HTML, along with a metadata README.md.
    
    Args:
        df: Cleaned DataFrame with analysis results
        summary_text: Executive summary as markdown string
        charts_dict: Dict of {chart_name: plotly_figure}
        output_dir: Directory to save outputs
        
    Returns:
        report_dir: The path to the timestamped folder holding exports
    """
    # Create timestamped output folder (YYYY-MM-DD_HHMM format)
    timestamp = datetime.now().strftime('%Y-%m-%d_%H%M')
    report_dir = f"{output_dir}/{timestamp}_analysis"
    os.makedirs(report_dir, exist_ok=True)
    
    # 1. Export cleaned CSV
    csv_path = f"{report_dir}/cleaned_data.csv"
    df.to_csv(csv_path, index=False)
    print(f"[OK] CSV exported: {csv_path}")
    
    # 2. Export PDF summary using fpdf2 fallback
    pdf_path = f"{report_dir}/summary_report.pdf"
    try:
        compile_pdf(summary_text, pdf_path)
        print(f"[OK] PDF exported: {pdf_path}")
    except Exception as e:
        print(f"[FAIL] PDF export failed: {e}")
        
    # 3. Export HTML with embedded Plotly charts
    html_path = f"{report_dir}/interactive_report.html"
    
    html_header = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Analysis Report - {timestamp}</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; color: #333; line-height: 1.6; background-color: #f9f9f9; }}
            .container {{ max-width: 1000px; margin: 0 auto; background: #fff; padding: 30px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); }}
            h1 {{ color: #1f77b4; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
            h2 {{ color: #ff7f0e; margin-top: 30px; }}
            p, li {{ font-size: 15px; }}
            .chart-container {{ margin: 30px 0; padding: 20px; border: 1px solid #eee; border-radius: 6px; background-color: #fafafa; }}
            .summary {{ background: #f0f7f4; padding: 20px; border-left: 4px solid #2ca02c; border-radius: 4px; margin-bottom: 30px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Executive Performance Report</h1>
            <div class="summary">
                {markdown_to_html(summary_text)}
            </div>
    """
    
    html_content = html_header
    
    # Embed all charts
    for chart_name, fig in charts_dict.items():
        # Sanitize chart name for element ID
        chart_id = re.sub(r'[^a-zA-Z0-9]', '_', chart_name)
        html_content += f"""
        <div class="chart-container">
            <h2>{chart_name}</h2>
            {fig.to_html(include_plotlyjs='cdn', include_mathjax=False, div_id=chart_id)}
        </div>
        """
        
    html_content += """
        </div>
    </body>
    </html>
    """
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"[OK] HTML exported: {html_path}")
    
    # 4. Create metadata README.md
    metadata = {
        'Generated': datetime.now().isoformat(),
        'Records': len(df),
        'Columns': list(df.columns),
        'Data Range': f"{df['date'].min()} to {df['date'].max()}" if 'date' in df.columns else "N/A"
    }
    
    metadata_path = f"{report_dir}/README.md"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        f.write("# Analysis Report\n\n")
        f.write("This directory contains the automated analytical export files for business stakeholders.\n\n")
        for key, value in metadata.items():
            f.write(f"- **{key}:** {value}\n")
            
    print(f"[OK] Metadata created: {metadata_path}")
    return report_dir

def verify_exports(report_dir):
    """Verify all export files are present, readable, and sized correctly."""
    print("\n--- Verifying Staged Output Files ---")
    required_files = ['cleaned_data.csv', 'summary_report.pdf', 'interactive_report.html', 'README.md']
    
    for filename in required_files:
        filepath = f"{report_dir}/{filename}"
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"[OK] {filename}: {file_size} bytes - Verified")
            assert file_size > 0, f"File {filename} is empty!"
        else:
            print(f"[FAIL] {filename}: MISSING")
            raise FileNotFoundError(f"Staged file {filename} not generated.")
            
    # Test CSV readability
    try:
        df_test = pd.read_csv(f"{report_dir}/cleaned_data.csv")
        print(f"[OK] CSV readable: {len(df_test)} rows, {len(df_test.columns)} columns")
        assert len(df_test) > 0, "CSV has zero rows!"
    except Exception as e:
        print(f"[FAIL] CSV read failed: {e}")
        raise e
        
    print("[SUCCESS] All export files validated successfully!\n")

def run_weekly_analysis():
    """Simulates a complete analytical workflow returning data, summary, and Plotly charts."""
    # Data Frame
    df = pd.DataFrame({
        'date': pd.date_range(end=datetime.now().date(), periods=30).astype(str),
        'revenue': [int(15000 + i * 200 + np.random.randint(-1500, 1500)) for i in range(30)],
        'active_users': [int(2200 + i * 15 + np.random.randint(-100, 100)) for i in range(30)],
        'churn_rate': [round(float(5.2 - i * 0.05 + np.random.uniform(-0.3, 0.3)), 2) for i in range(30)]
    })
    
    # Executive Summary Text
    summary = """# Customer Churn & Performance Report

## Executive Summary
Customer churn is the leading threat to our recurring revenue, costing the business an estimated $2 million in lost subscriptions annually. By analyzing logs of 50,000 active customers over 24 months, we isolated specific support response speed bottlenecks.

## Key Findings
- Customers with support under 2 hours exhibit an exceptionally low churn rate of 3.0%.
- Customers forced to wait over 24 hours experience a churn rate of 12.0%.
- Reducing support wait times under 2 hours will recover $400,000 in annual revenue.

## Action Plan
- Hire 2 additional technical support specialists by Jan 31 to optimize average queue lengths.
- Establish a firm SLA response target of under 2 hours for all tier-1 helpdesk tickets.
- Implement priority routing rules in the ticketing software for high-value enterprise accounts.
"""

    # Plotly Figures
    fig_rev = go.Figure(data=go.Scatter(x=df['date'], y=df['revenue'], mode='lines+markers', name='Revenue ($)'))
    fig_rev.update_layout(title='Daily Revenue Trend', xaxis_title='Date', yaxis_title='Revenue ($)')
    
    fig_churn = go.Figure(data=go.Bar(x=df['date'], y=df['churn_rate'], name='Churn Rate (%)'))
    fig_churn.update_layout(title='Daily Churn Rate Trend', xaxis_title='Date', yaxis_title='Churn Rate (%)')
    
    charts = {
        'Revenue Trend': fig_rev,
        'Churn Rate Trend': fig_churn
    }
    
    return df, summary, charts

def scheduled_export():
    """Target function executed on scheduling ticks."""
    print(f"[{datetime.now()}] Running scheduled analytical report export...")
    df, summary, charts = run_weekly_analysis()
    report_dir = export_analysis(df, summary, charts, 'output')
    print(f"[{datetime.now()}] Scheduled export complete: {report_dir}")

def main():
    # 1. Run single pass generation
    print("Executing single-pass export analysis...")
    df, summary, charts = run_weekly_analysis()
    report_dir = export_analysis(df, summary, charts, 'output')
    print(f"All formats successfully written to: {report_dir}")
    
    # 2. Verify output files
    verify_exports(report_dir)
    
    # 3. Check for scheduler flag
    if '--schedule' in sys.argv:
        print("Starting report scheduler. Will run scheduled export every minute (for validation test)...")
        # Run every 1 minute for demonstrative scheduler test
        schedule.every(1).minutes.do(scheduled_export)
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("Scheduler stopped by user request.")

if __name__ == "__main__":
    main()
