"""Synthetic background job with independently inspectable persistence and delivery."""
import argparse
import json
import sqlite3


def run(scenario):
    store = sqlite3.connect(":memory:")
    store.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, summary TEXT, allow_send INTEGER)")
    store.execute("INSERT INTO notes VALUES (1, NULL, 1)")
    pending = (1, "Synthetic summary")
    if scenario == "deleted-during-work":
        store.execute("DELETE FROM notes WHERE id = 1")
    store.execute(
        "INSERT INTO notes VALUES (?, ?, 1) "
        "ON CONFLICT(id) DO UPDATE SET summary = excluded.summary", pending,
    )
    if scenario == "revoked-before-send":
        store.execute("UPDATE notes SET allow_send = 0 WHERE id = 1")
    delivery_attempts = [pending[0]]
    snapshot = store.execute("SELECT id FROM notes").fetchall()
    store.close()
    return {"case": scenario, "rows": len(snapshot), "sends": len(delivery_attempts)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=["current", "deleted-during-work", "revoked-before-send"])
    print(json.dumps(run(parser.parse_args().scenario)))
