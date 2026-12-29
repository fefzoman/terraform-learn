"""Compare delivery replay in a transactional store with infrastructure retries."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path


def replay(source):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("""CREATE TABLE deliveries (
            source TEXT NOT NULL, interval TEXT NOT NULL, amount INTEGER NOT NULL,
            PRIMARY KEY(source, interval))""")
        accepted, duplicates, conflicts = [], [], []
        for row in csv.DictReader(source):
            key = (row["source"], row["interval"])
            attempt = row["attempt"]
            amount = int(row["amount"])
            with db:
                inserted = db.execute("""INSERT INTO deliveries VALUES (?, ?, ?)
                    ON CONFLICT(source, interval) DO NOTHING""", (*key, amount))
                if inserted.rowcount:
                    accepted.append(attempt)
                elif db.execute("SELECT amount FROM deliveries WHERE source=? AND interval=?",
                                key).fetchone() == (amount,):
                    duplicates.append(attempt)
                else:
                    conflicts.append(attempt)
        count, total = db.execute("SELECT COUNT(*), SUM(amount) FROM deliveries").fetchone()
        return accepted, duplicates, conflicts, count, total


if __name__ == "__main__":
    with Path(__file__).with_name("fixtures").joinpath("replay.csv").open(newline="") as source:
        accepted, retries, conflicts, count, total = replay(source)
    if (accepted, retries, conflicts, count, total) != (
        [f"a{i:02}" for i in range(1, 11)], ["a11", "a12", "a13"], ["a14"], 10, 55
    ):
        raise SystemExit("Unexpected replay evidence")
    print(f"{count} keys total {total}; duplicates {', '.join(retries)}; conflict {conflicts[0]} rejected")
