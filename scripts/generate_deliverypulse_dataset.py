import csv
import random
from datetime import datetime, timedelta

OUTPUT_CSV = "data/raw/deliverypulse_raw.csv"
NUM_ROWS = 10000

customer_first_names = [
    "Ava", "Noah", "Sophia", "Liam", "Emma", "Elijah", "Olivia", "Lucas", "Mia", "Ethan",
    "Isabella", "William", "Charlotte", "James", "Amelia", "Michael", "Harper", "Benjamin", "Evelyn", "Logan"
]
customer_last_names = [
    "Smith", "Johnson", "Brown", "Williams", "Jones", "Garcia", "Miller", "Davis", "Taylor", "Anderson",
    "Thomas", "Jackson", "White", "Harris", "Martin", "Thompson", "Moore", "Clark", "Lewis", "Lee"
]

rider_names = [
    "Mia Patel", "Noah Chen", "Aiden Nguyen", "Emma Brown", "Olivia Wilson", "Lucas Martinez", "Ava Davies",
    "Ethan Murphy", "Sophia Lopez", "Liam Clark", "Isabella Turner", "Mason Rivera", "Aria Taylor", "Elijah Ross",
    "Archer Campbell", "Nora Brooks", "Henry Foster", "Zoe Reed", "Mila Flores", "Owen Bell"
]

zones = ["North", "East", "South", "West", "Central"]
regions = ["North", "East", "South", "West", "Central"]
restaurants = [
    (401, "Sizzle House"), (402, "Urban Bites"), (403, "Peak Pizza"), (404, "Green Bowl"),
    (405, "Noodle Nest"), (406, "Spice Route"), (407, "Quick Curry"), (408, "Taco Town"),
    (409, "Burger Barn"), (410, "Garden Grill")
]

complaint_reasons = [
    "Food arrived cold", "Missing item", "Driver took wrong route", "Order was delayed", "Incorrect item delivered",
    "Food was spilled", "Driver was rude", "Packaging damaged"
]
refund_reasons = [
    "Delay compensation", "Item missing", "Order incorrect", "Customer dissatisfaction", "Quality issue"
]
payment_methods = ["Credit Card", "Debit Card", "Digital Wallet", "Cash", "Gift Voucher"]

start_date = datetime(2026, 7, 1, 8, 0)

with open(OUTPUT_CSV, mode="w", newline='', encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "order_id",
        "order_datetime",
        "customer_id",
        "customer_name",
        "customer_phone",
        "rider_id",
        "rider_name",
        "rider_region",
        "restaurant_id",
        "restaurant_name",
        "pickup_time",
        "delivered_time",
        "delivery_minutes",
        "distance_km",
        "zone",
        "sla_target_minutes",
        "sla_violation",
        "rider_delay_minutes",
        "restaurant_delay_minutes",
        "customer_complaint",
        "complaint_reason",
        "refund_amount",
        "refund_reason",
        "peak_hour_flag",
        "payment_method"
    ])

    order_id = 10001
    customer_id = 20001
    rider_id = 30001

    for row_index in range(NUM_ROWS):
        order_dt = start_date + timedelta(minutes=random.randint(0, 14 * 24 * 60))
        is_peak_hour = order_dt.hour in [12, 13, 18, 19, 20]
        violation_prob = 0.28 if is_peak_hour else 0.12
        sla_violation = 1 if random.random() < violation_prob else 0
        complaint_prob = 0.18 if sla_violation else 0.08
        refund_prob = 0.35 if sla_violation else 0.03

        distance_km = round(random.uniform(1.0, 7.5), 1)
        base_travel_time = distance_km * random.uniform(5.5, 7.0)
        rider_delay_minutes = round(random.uniform(0.0, 10.0), 1) if sla_violation else round(random.uniform(0.0, 4.0), 1)
        restaurant_delay_minutes = round(random.uniform(0.0, 5.0), 1) if sla_violation else round(random.uniform(0.0, 2.0), 1)

        total_minutes = max(8.0, base_travel_time + rider_delay_minutes + restaurant_delay_minutes)
        sla_target_minutes = 30
        if sla_violation:
            total_minutes = max(total_minutes, sla_target_minutes + random.randint(1, 12))
        else:
            total_minutes = min(total_minutes, sla_target_minutes)

        pickup_dt = order_dt + timedelta(minutes=random.randint(3, 7))
        delivered_dt = pickup_dt + timedelta(minutes=int(total_minutes))

        complaint = "yes" if random.random() < complaint_prob else "no"
        complaint_reason = random.choice(complaint_reasons) if complaint == "yes" else ""
        refund = random.random() < refund_prob
        refund_amount = round(random.uniform(4.0, 18.0), 2) if refund else 0.00
        refund_reason = random.choice(refund_reasons) if refund else ""

        writer.writerow([
            order_id,
            order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            customer_id,
            f"{random.choice(customer_first_names)} {random.choice(customer_last_names)}",
            f"+1{random.randint(200, 999)}{random.randint(100, 999)}{random.randint(1000, 9999)}",
            rider_id,
            random.choice(rider_names),
            random.choice(regions),
            random.choice(restaurants)[0],
            random.choice(restaurants)[1],
            pickup_dt.strftime("%Y-%m-%d %H:%M:%S"),
            delivered_dt.strftime("%Y-%m-%d %H:%M:%S"),
            round(total_minutes, 1),
            distance_km,
            random.choice(zones),
            sla_target_minutes,
            sla_violation,
            rider_delay_minutes,
            restaurant_delay_minutes,
            complaint,
            complaint_reason,
            f"{refund_amount:.2f}",
            refund_reason,
            "yes" if is_peak_hour else "no",
            random.choice(payment_methods)
        ])

        order_id += 1
        customer_id += 1
        if (row_index + 1) % 50 == 0:
            rider_id += 1
