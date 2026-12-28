"""A faster query only counts if every row still matches. Uses SQLite, no setup."""
import argparse, random, sqlite3, statistics, time

SLOW = """
SELECT c.id,
  (SELECT COALESCE(SUM(cents),0) FROM orders  o WHERE o.customer_id=c.id) AS spent,
  (SELECT COALESCE(SUM(cents),0) FROM refunds r WHERE r.customer_id=c.id) AS refunded,
  (SELECT COALESCE(SUM(cents),0) FROM orders  o WHERE o.customer_id=c.id) -
  (SELECT COALESCE(SUM(cents),0) FROM refunds r WHERE r.customer_id=c.id) AS net
FROM customers c ORDER BY c.id
"""
REWRITE = """
WITH o AS (SELECT customer_id, SUM(cents) t FROM orders  GROUP BY customer_id),
     r AS (SELECT customer_id, SUM(cents) t FROM refunds GROUP BY customer_id)
SELECT c.id, COALESCE(o.t,0), COALESCE(r.t,0), COALESCE(o.t,0)-COALESCE(r.t,0)
FROM customers c LEFT JOIN o ON o.customer_id=c.id LEFT JOIN r ON r.customer_id=c.id
ORDER BY c.id
"""
# Looks tidy, runs fast, silently multiplies rows: each order pairs with each refund.
WRONG = """
SELECT c.id, COALESCE(SUM(o.cents),0), COALESCE(SUM(r.cents),0),
       COALESCE(SUM(o.cents),0)-COALESCE(SUM(r.cents),0)
FROM customers c
LEFT JOIN orders o ON o.customer_id=c.id
LEFT JOIN refunds r ON r.customer_id=c.id
GROUP BY c.id ORDER BY c.id
"""

def build(customers, orders, refunds, seed=7):
    rng = random.Random(seed)
    db = sqlite3.connect(":memory:")
    db.executescript("""CREATE TABLE customers(id INTEGER PRIMARY KEY);
        CREATE TABLE orders(customer_id INT, cents INT);
        CREATE TABLE refunds(customer_id INT, cents INT);""")
    db.executemany("INSERT INTO customers VALUES (?)", [(i,) for i in range(1, customers + 1)])
    for table, n in (("orders", orders), ("refunds", refunds)):
        db.executemany(f"INSERT INTO {table} VALUES (?,?)",
                       ((rng.randint(1, customers), rng.randint(100, 20000)) for _ in range(n)))
    return db

def timed(db, sql, repeat):
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        rows = db.execute(sql).fetchall()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times), rows

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--customers", type=int, default=2000)
    p.add_argument("--orders", type=int, default=50000)
    p.add_argument("--refunds", type=int, default=5000)
    a = p.parse_args()
    db = build(a.customers, a.orders, a.refunds)
    base_ms, truth = timed(db, SLOW, 3)
    print(f"{'query':28}{'median ms':>11}  rows match?")
    print(f"{'original':28}{base_ms:>11.1f}  (reference)")
    def report(label, sql):
        ms, rows = timed(db, sql, 3)
        bad = sum(x != y for x, y in zip(rows, truth)) + abs(len(rows) - len(truth))
        print(f"{label:28}{ms:>11.1f}  {'yes' if not bad else f'NO, {bad} rows differ'}")
    report("rewrite", REWRITE)
    report("double join (wrong)", WRONG)
    db.execute("CREATE INDEX i1 ON orders(customer_id, cents)")
    db.execute("CREATE INDEX i2 ON refunds(customer_id, cents)")
    report("original + two indexes", SLOW)
    report("rewrite + two indexes", REWRITE)
