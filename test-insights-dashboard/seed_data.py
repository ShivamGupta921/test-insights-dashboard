import json, os
from app import get_db_connection, init_db
init_db()
SAMPLES = [
    {"project":"Login API","module":"Auth","total":50,"passed":45,"failed":3,"skipped":2,"date":"2025-10-24"},
    {"project":"Payment API","module":"Checkout","total":60,"passed":52,"failed":6,"skipped":2,"date":"2025-10-25"},
    {"project":"Login API","module":"Auth","total":50,"passed":46,"failed":2,"skipped":2,"date":"2025-10-26"},
    {"project":"Search","module":"Core","total":40,"passed":38,"failed":1,"skipped":1,"date":"2025-10-26"},
    {"project":"Payment API","module":"Checkout","total":60,"passed":50,"failed":8,"skipped":2,"date":"2025-10-27"}
]

conn = get_db_connection()
cur = conn.cursor()
for s in SAMPLES:
    cur.execute("""
      INSERT INTO test_runs (project, module, total, passed, failed, skipped, date, raw_json)
      VALUES (?,?,?,?,?,?,?,?)
    """, (s["project"], s.get("module"), s["total"], s["passed"], s["failed"], s["skipped"], s["date"], json.dumps(s)))
conn.commit()
conn.close()
print("Seed data inserted.")
