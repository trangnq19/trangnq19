"""Generate synthetic raw source tables, with the traps real ledgers have.

Everything is random. The traps are deliberate:
  1. Bank top-ups carry the person in `bank_payer_id`; `user_id` is empty.
  2. A split transfer is one parent row plus child rows that sum to it.
  3. Before STATUS_FIX_DATE, finished transactions stayed in 'processing'.
  4. Some rows carry the placeholder id '0'.
  5. Membership is a snapshot of today only.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(11)
HERE = Path(__file__).parent

N_PEOPLE = 1_500
START = date(2025, 1, 1)
DAYS = 181                      # January to June
STATUS_FIX_DATE = date(2025, 3, 1)

USER_TYPES = ["deposit_wallet", "deposit_bank", "withdraw", "transfer_out", "split_transfer"]
SYSTEM_TYPES = ["interest", "refund"]


def when():
    d = START + timedelta(days=random.randrange(DAYS))
    return datetime(d.year, d.month, d.day, random.randrange(24), random.randrange(60))


def status_for(ts):
    if ts.date() < STATUS_FIX_DATE:
        return random.choices(["processing", "failed"], weights=[95, 5])[0]
    return random.choices(["success", "refunded", "failed"], weights=[90, 4, 6])[0]


people = [f"p{i:05d}" for i in range(N_PEOPLE)]
accounts, members = [], []
for i, owner in enumerate(people[:900]):
    acc = f"acc{i:05d}"
    accounts.append([acc, owner, (START - timedelta(days=random.randrange(200))).isoformat(),
                     random.random() < 0.1])
    members.append([acc, owner, "owner", "active"])
    for p in random.sample(people, random.choice([0, 0, 1, 2, 4])):
        if p != owner:
            members.append([acc, p, random.choice(["member", "member", "co_owner"]),
                            random.choices(["active", "left"], weights=[85, 15])[0]])

by_account = {}
for acc, p, _, _ in members:
    by_account.setdefault(acc, []).append(p)

ledger, tid = [], 0


def row(parent, ttype, acc, person, ts, amount, status):
    global tid
    tid += 1
    bank = ttype == "deposit_bank"
    ledger.append([tid, parent or "", ttype, acc,
                   "" if bank else person, person if bank else "",
                   status, ts.isoformat(sep=" "), amount])
    return tid


for acc, ppl in by_account.items():
    # Each account is busy in a random subset of months, like real usage.
    active_months = {m for m in range(1, 7) if random.random() < 0.55}
    for _ in range(random.randint(2, 25)):
        ts = when()
        if ts.month not in active_months:
            continue
        person = random.choice(ppl)
        if random.random() < 0.02:
            person = "0"                                   # trap 4
        ttype = random.choices(USER_TYPES + SYSTEM_TYPES, weights=[40, 20, 15, 10, 5, 7, 3])[0]
        status = status_for(ts)
        if ttype == "split_transfer":                      # trap 2
            parts = [random.randint(1, 50) * 10_000 for _ in range(random.randint(2, 4))]
            parent = row(None, "split_parent", acc, person, ts, sum(parts), status)
            for amt in parts:
                row(parent, "transfer_out", acc, person, ts, amt, status)
        else:
            sys_row = ttype in SYSTEM_TYPES
            row(None, ttype, acc, "" if sys_row else person, ts,
                random.randint(1, 200) * 10_000, status)

def write(name, header, rows):
    with (HERE / f"{name}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

write("raw_ledger", ["txn_id", "parent_txn_id", "txn_type", "account_id", "user_id",
                     "bank_payer_id", "status", "created_at", "amount"], ledger)
write("raw_account", ["account_id", "owner_id", "created_date", "is_promo"], accounts)
write("raw_membership", ["account_id", "person_id", "role", "member_status"], members)
print(f"raw_ledger {len(ledger)} rows · raw_account {len(accounts)} · raw_membership {len(members)}")
