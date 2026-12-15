"""Write synthetic source tables for the analytics space. No company data is used.

The transaction table carries the traps the real one had:
- bank top-ups are logged twice, so COUNT(*) overstates transactions
- one person transacts in several months, rails and roles, so distinct counts overlap across groups
- a small share of rows has no user type, a real NULL that must not be confused with a rolled-up total
"""
import csv
import random
from pathlib import Path

random.seed(11)
HERE = Path(__file__).parent
MONTHS = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06"]

rows, txn_no = [], 0
for u in range(4000):
    user_id = f"u{u:05d}"
    first = random.randrange(len(MONTHS))
    active = [m for i, m in enumerate(MONTHS) if i >= first and random.random() < 0.55] or [MONTHS[first]]
    role = "owner" if random.random() < 0.4 else "member"
    seen = False
    for i, month in enumerate(MONTHS):
        if month not in active:
            continue
        prev = MONTHS[i - 1] if i else None
        user_type = "new" if not seen else ("retained" if prev in active else "reactivated")
        seen = True
        if random.random() < 0.02:
            user_type = ""
        for _ in range(random.choice([1, 1, 2, 3, 5])):
            txn_no += 1
            action = random.choices(["deposit", "withdraw", "spend"], [55, 20, 25])[0]
            rail = random.choice(["wallet", "bank"]) if action == "deposit" else "wallet"
            status = random.choices(["success", "failed", "refunded"], [90, 7, 3])[0]
            amount = random.choice([20, 50, 100, 200, 500]) * 1000
            receiver = f"r{random.randrange(6000):05d}" if action == "spend" else ""
            row = [f"t{txn_no:07d}", user_id, month, rail, user_type, action, role, status, amount,
                   amount if action == "deposit" else 0, amount if action != "deposit" else 0, receiver]
            rows.append(row)
            if action == "deposit" and rail == "bank":
                rows.append(row)

with open(HERE / "txn.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["txn_id", "user_id", "month", "rail", "user_type", "action", "role", "status",
                "amount", "amount_in", "amount_out", "receiver_id"])
    w.writerows(rows)

accounts = []
for a in range(2500):
    owner = f"u{random.randrange(4000):05d}"
    accounts.append([f"a{a:05d}", owner, random.choice(["personal", "group", "family"]),
                     random.choices(["1", "2-5", "6+"], [50, 40, 10])[0]])
with open(HERE / "accounts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["account_id", "owner_id", "account_type", "size_bucket"])
    w.writerows(accounts)

print(f"  sample: {len(rows):,} transaction rows ({txn_no:,} transactions), {len(accounts):,} accounts")
