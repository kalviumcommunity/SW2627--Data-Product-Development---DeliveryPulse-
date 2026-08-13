import os
import logging
import smtplib
from email.mime.text import MIMEText
from datetime import date
import pandas as pd


def _find_column(df: pd.DataFrame, candidates):
    cols = list(df.columns)
    lower = [c.lower() for c in cols]
    for cand in candidates:
        if cand in cols:
            return cand
    for cand in candidates:
        for i, l in enumerate(lower):
            if cand in l:
                return cols[i]
    return None


def generate_report(df: pd.DataFrame, report_date: date):
    """Generate structured text report from analysis output.

    The function is tolerant of common column-name variations. It returns
    a plain-text report including KPI summary, a key finding, and a
    recommended action.
    """
    revenue_col = _find_column(df, ["revenue", "amount", "order_amount", "total"])
    customer_col = _find_column(df, ["customer_id", "customer", "cust_id", "user_id"])
    segment_col = _find_column(df, ["segment", "segment_name", "group"])

    # Safe aggregations
    try:
        revenue = float(df[revenue_col].sum()) if revenue_col and pd.api.types.is_numeric_dtype(df[revenue_col]) else 0.0
    except Exception:
        revenue = 0.0

    try:
        customers = int(df[customer_col].nunique()) if customer_col else 0
    except Exception:
        customers = 0

    try:
        avg_order = float(df[revenue_col].mean()) if revenue_col and pd.api.types.is_numeric_dtype(df[revenue_col]) else 0.0
    except Exception:
        avg_order = 0.0

    lines = []
    lines.append("WEEKLY ANALYTICS REPORT")
    lines.append("Date: " + str(report_date))
    lines.append("")
    lines.append("== KPI SUMMARY ==")
    lines.append("Total Revenue: $" + f"{revenue:,.0f}")
    lines.append("Active Customers: " + f"{customers:,}")
    lines.append("Average Order: $" + f"{avg_order:,.2f}")
    lines.append("")
    lines.append("== KEY FINDING ==")

    top_seg = "n/a"
    if segment_col and revenue_col and segment_col in df.columns and revenue_col in df.columns:
        try:
            top_seg = df.groupby(segment_col)[revenue_col].sum().idxmax()
        except Exception:
            top_seg = "n/a"

    lines.append("Top segment: " + str(top_seg))
    lines.append("")
    lines.append("== RECOMMENDED ACTION ==")
    lines.append("Allocate resources to high-growth segments.")

    return "\n".join(lines)


def send_report(report_text: str, recipient: str, subject: str = "Weekly Analytics Report") -> bool:
    """Send a plain-text report via SMTP.

    Uses environment variables for credentials and server settings.
    Returns True on success, False on failure. Failures are logged but do
    not raise exceptions.
    """
    sender = os.environ.get("SENDER_EMAIL")
    password = os.environ.get("SENDER_PASSWORD")
    smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))

    if not sender or not password:
        logging.warning("Email not configured (SENDER_EMAIL/SENDER_PASSWORD). Skipping send_report.")
        return False

    msg = MIMEText(report_text)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    try:
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
        server.starttls()
        server.login(sender, password)
        server.send_message(msg)
        server.quit()
        logging.info("Report sent to %s", recipient)
        return True
    except Exception as e:
        logging.exception("Failed to send report: %s", e)
        return False
