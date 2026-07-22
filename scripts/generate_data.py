"""Synthetic data generator - Enterprise Contact Center Analytics Platform.

Generates:
- agents.json (dimension, generated once)
- customers.json (dimension, generated once)
- queues.json (dimension, generated once)
- data/raw/<year>/<month>/<day>/interactions.json (daily fact data)

Usage:
  python generate_datapy --start-date 2026-06-01 --end-date 2026-06-30 --daily-volume 12000

"""

import argparse
import json
import os
import random
import uuid
from datetime import datetime, timedelta

from faker import Faker

fake=Faker()
Faker.seed(42)
random.seed(42)


#Dimension reference data

QUEUES = [
    {"queue_id": "Q001", "queue_name": "Card Disputes", "sla_threshold_seconds": 420},
    {"queue_id": "Q002", "queue_name": "Loan Servicing", "sla_threshold_seconds": 600},
    {"queue_id": "Q003", "queue_name": "Trading Support", "sla_threshold_seconds": 300},
    {"queue_id": "Q004", "queue_name": "Fraud & Security", "sla_threshold_seconds": 240},
    {"queue_id": "Q005", "queue_name": "Account Access", "sla_threshold_seconds": 360},
    {"queue_id": "Q006", "queue_name": "General Billing", "sla_threshold_seconds": 480},
]
 
TEAMS = ["Alpha", "Bravo", "Charlie", "Delta"]
ACCOUNT_TYPES = ["Checking", "Savings", "Brokerage", "Credit"]
REGIONS = ["Northeast", "Midwest", "South", "West"]
RESOLUTION_STATUSES = ["Resolved", "Escalated", "Unresolved"]
RESOLUTION_WEIGHTS = [0.80, 0.15, 0.05]

def generate_agents(n=150):
    agents = []
    for i in range(1, n + 1):
        hire_date = fake.date_between(start_date="-6y", end_date="-30d")
        tenure_months = max(1, (datetime.now().date() - hire_date).days // 30)
        agents.append({
            "agent_id": f"AGT{i:05d}",
            "agent_name": fake.name(),
            "team": random.choice(TEAMS),
            "tenure_months": tenure_months,
            "hire_date": hire_date.isoformat(),
        })
    return agents
    
def generate_customers(n=20000):
    customers = []
    for i in range(1, n + 1):
        account_open = fake.date_between(start_date="-8y", end_date="-15d")
        tenure_months = max(1, (datetime.now().date() - account_open).days // 30)
        customers.append({
            "customer_id": f"CUST{i:07d}",
            "account_type": random.choice(ACCOUNT_TYPES),
            "account_tenure_months": tenure_months,
            "region": random.choice(REGIONS),
        })
    return customers
 
 
def generate_queues():
    return QUEUES
 
 
def generate_daily_interactions(target_date, agents, customers, daily_volume):
    interactions = []
    for _ in range(daily_volume):
        queue = random.choice(QUEUES)
        is_fraud = queue["queue_id"] == "Q004" and random.random() < 0.6
        # Occasionally misroute a fraud flag to another queue, to give validation something to catch
        if random.random() < 0.02:
            is_fraud = not is_fraud
 
        talk_time = random.randint(30, 900)
        hold_time = random.randint(0, 300)
        wrap_time = random.randint(10, 180)
        handle_time = talk_time + hold_time + wrap_time
 
        interaction_time = datetime.combine(
            target_date, datetime.min.time()
        ) + timedelta(seconds=random.randint(0, 86399))
 
        csat_score = random.choices(
            [None, 1, 2, 3, 4, 5],
            weights=[0.35, 0.03, 0.05, 0.12, 0.20, 0.25],
        )[0]
 
        interactions.append({
            "interaction_id": str(uuid.uuid4()),
            "interaction_type": random.choice(["Call", "Chat"]),
            "date_key": int(target_date.strftime("%Y%m%d")),
            "agent_id": random.choice(agents)["agent_id"],
            "customer_id": random.choice(customers)["customer_id"],
            "queue_id": queue["queue_id"],
            "talk_time_seconds": talk_time,
            "hold_time_seconds": hold_time,
            "wrap_time_seconds": wrap_time,
            "handle_time_seconds": handle_time,
            "resolution_status": random.choices(RESOLUTION_STATUSES, weights=RESOLUTION_WEIGHTS)[0],
            "csat_score": csat_score,
            "fraud_flag": is_fraud,
            "created_at": interaction_time.isoformat(),
        })
    return interactions
 
 
def write_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
 
 
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--daily-volume", type=int, default=12000)
    parser.add_argument("--num-agents", type=int, default=150)
    parser.add_argument("--num-customers", type=int, default=20000)
    parser.add_argument("--output-dir", default="data/raw")
    args = parser.parse_args()
 
    start = datetime.strptime(args.start_date, "%Y-%m-%d").date()
    end = datetime.strptime(args.end_date, "%Y-%m-%d").date()
 
    print(f"Generating dimension data: {args.num_agents} agents, {args.num_customers} customers, {len(QUEUES)} queues...")
    agents = generate_agents(args.num_agents)
    customers = generate_customers(args.num_customers)
    queues = generate_queues()
 
    write_json(agents, "data/dimensions/agents.json")
    write_json(customers, "data/dimensions/customers.json")
    write_json(queues, "data/dimensions/queues.json")
    print("Dimension files written to data/dimensions/")
 
    current = start
    total_days = (end - start).days + 1
    day_count = 0
 
    while current <= end:
        day_count += 1
        interactions = generate_daily_interactions(current, agents, customers, args.daily_volume)
        out_path = os.path.join(
            args.output_dir,
            str(current.year),
            f"{current.month:02d}",
            f"{current.day:02d}",
            "interactions.json",
        )
        write_json(interactions, out_path)
        print(f"[{day_count}/{total_days}] {current.isoformat()} -> {len(interactions)} interactions -> {out_path}")
        current += timedelta(days=1)
 
    print("Done.")
 
 
if __name__ == "__main__":
    main()
 


