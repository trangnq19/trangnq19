"""Generate a small synthetic transaction table for the examples.

Nothing here comes from a real system: users, accounts and amounts are random.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)

N_USERS = 2_000
START = date(2025, 6, 1)
DAYS = 61  # June and July

RAILS = ["wallet", "bank"]
SEGMENTS = ["new", "retained", "resurrected"]
SIZES = ["1", "2", "3-5", "6+"]
PROGRAM = ["none", "promo"]

out = Path(__file__).with_name("txn.csv")
with out.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["txn_id", "user_id", "account_id", "txn_date", "rail",
                "segment", "size_bucket", "program", "amount"])
    txn_id = 0
    for u in range(N_USERS):
        user = f"u{u:05d}"
        segment = random.choices(SEGMENTS, weights=[3, 6, 1])[0]
        accounts = [f"a{u:05d}_{k}" for k in range(random.choice([1, 1, 1, 2, 3]))]
        for _ in range(random.randint(1, 12)):
            txn_id += 1
            acc = random.choice(accounts)
            w.writerow([
                txn_id, user, acc,
                (START + timedelta(days=random.randrange(DAYS))).isoformat(),
                random.choices(RAILS, weights=[7, 3])[0],
                segment,
                random.choice(SIZES),
                random.choices(PROGRAM, weights=[8, 2])[0],
                random.randint(10, 500) * 1000,
            ])
print(f"wrote {txn_id} rows to {out}")
