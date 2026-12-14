"""Generate synthetic raw tables for the CDP model. No company data is used.

The raw tables carry the same traps the real sources had:
- an install has no user_id until the person signs up, and some sign up after the snapshot
- the order log has one row per status change, and some orders are cancelled
- rows newer than the snapshot date are present, as they are during a backfill
- support tickets synced from two help-desk tools can arrive twice
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(7)
OUT = Path(__file__).parent
AS_OF = datetime(2025, 5, 31)

SERVICES = [
    ("bike_instant", 38), ("bike_2h", 18), ("bike_4h", 8), ("bike_eco", 8),
    ("bulky_1h", 8), ("bulky_2h", 5), ("truck", 7), ("eco_truck", 3), ("intercity", 5),
]


def pick(pairs):
    return random.choices([p[0] for p in pairs], weights=[p[1] for p in pairs])[0]


def ts(d):
    return d.strftime("%Y-%m-%d %H:%M:%S")


def write(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


devices, users, orders, events, subs, tickets = [], [], [], [], [], []
order_no = ticket_no = 0

for i in range(3000):
    device_id = f"d{i:05d}"
    install = AS_OF + timedelta(days=1) - timedelta(days=random.randint(0, 240), minutes=random.randint(1, 1439))
    devices_row = [device_id, ts(install), "", int(random.random() < 0.7)]
    events.append([device_id, "session_app_start", ts(install)])

    if random.random() >= 0.8:
        devices.append(devices_row)
        continue

    user_id = f"u{i:05d}"
    signup = install + timedelta(minutes=random.randint(5, 60 * 24 * 3))
    devices_row[2] = user_id
    devices.append(devices_row)
    users.append([user_id, f"uuid-{i:05d}", ts(signup), random.choice(["HCM", "HN", "DN"]),
                  "sme" if random.random() < 0.3 else "individual",
                  random.choice(["organic", "referral", "ads"])])

    for _ in range(random.choice([0, 0, 1, 2, 3, 5, 8, 13, 21])):
        created = signup + timedelta(minutes=random.randint(10, 60 * 24 * 240))
        if created > AS_OF + timedelta(days=3):
            continue
        order_no += 1
        service = pick(SERVICES)
        heavy = service in ("truck", "eco_truck", "intercity")
        gsv = round(random.uniform(15, 60) * (4 if heavy else 1)) * 1000
        promo = random.choice(["", "", "", "PROMO5K"])
        final = "completed" if random.random() < 0.88 else "cancelled"
        oid = f"o{order_no:06d}"
        orders.append([oid, user_id, service, "created", ts(created), ts(created), gsv, promo])
        done = created + timedelta(minutes=random.randint(20, 180))
        orders.append([oid, user_id, service, final, ts(created), ts(done), gsv, promo])

    for _ in range(random.choice([0, 0, 1, 2, 4])):
        when = AS_OF - timedelta(days=random.randint(0, 20), minutes=random.randint(0, 1439))
        events.append([device_id, "recipient_details_screen_show", ts(when)])

    if random.random() < 0.15:
        start = signup + timedelta(days=random.randint(1, 120))
        subs.append([user_id, random.choice(["basic", "plus"]), start.date(), (start + timedelta(days=30)).date()])

    if random.random() < 0.12 and signup < AS_OF - timedelta(days=1):
        ticket_no += 1
        opened = AS_OF - timedelta(days=random.randint(0, min(45, (AS_OF - signup).days - 1)))
        row = [f"t{ticket_no:05d}", user_id, random.choice(["chat", "email", "call"]), ts(opened),
               random.choice(["", "1", "3", "4", "5"])]
        tickets.append(row)
        if random.random() < 0.2:
            tickets.append(row)

write("raw_devices", ["device_id", "install_datetime", "user_id", "push_opt_in"], devices)
write("raw_users", ["user_id", "uuid", "signup_datetime", "city", "user_type", "signup_source"], users)
write("raw_order_log", ["order_id", "user_id", "service", "status", "created_at", "updated_at", "gsv", "promo_code"], orders)
write("raw_app_events", ["device_id", "event_name", "event_datetime"], events)
write("raw_subscriptions", ["user_id", "pack", "start_date", "end_date"], subs)
write("raw_tickets", ["ticket_id", "user_id", "channel", "opened_at", "csat"], tickets)
print(f"  raw: {len(devices)} devices, {len(users)} users, {len(orders)} order-log rows, "
      f"{len(events)} events, {len(tickets)} ticket rows")
