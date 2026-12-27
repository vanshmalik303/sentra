"""Saves reports. Uses Postgres when DATABASE_URL is set, and a small SQLite file when it is not."""

import json
import os
import sqlite3
import time
import uuid
from contextlib import closing
from pathlib import Path

DATABASE_URL = os.environ.get("DATABASE_URL")
DATABASE = os.environ.get("SENTRA_DATABASE", str(Path(__file__).parent / "sentra.db"))

# This SQL works in both databases.
TABLES = [
    """CREATE TABLE IF NOT EXISTS reports (
        id TEXT PRIMARY KEY, owner TEXT NOT NULL, report TEXT NOT NULL, created DOUBLE PRECISION NOT NULL
    )""",
    "CREATE TABLE IF NOT EXISTS scan_times (visitor TEXT NOT NULL, moment DOUBLE PRECISION NOT NULL)",
]


def run(*commands):
    """Runs (sql, values) commands together, and returns the result of the last one."""
    if DATABASE_URL:
        import psycopg  # Only needed online.

        connection = psycopg.connect(DATABASE_URL)
    else:
        connection = sqlite3.connect(DATABASE)

    with closing(connection), connection:
        for table in TABLES:
            connection.execute(table)
        for sql, values in commands:
            result = connection.execute(sql if DATABASE_URL else sql.replace("%s", "?"), values)
        # SELECT gives rows. Other commands give the number of changed rows.
        return result.fetchall() if result.description else result.rowcount


def save_report(owner, report):
    scan_id = str(uuid.uuid4())
    run(("INSERT INTO reports VALUES (%s, %s, %s, %s)", (scan_id, owner, json.dumps(report), time.time())))
    return scan_id


def get_report(owner, scan_id):
    rows = run(("SELECT report FROM reports WHERE id = %s AND owner = %s", (scan_id, owner)))
    return json.loads(rows[0][0]) if rows else None


def get_scans(owner):
    """The rows of the My scans list, newest first."""
    rows = run(("SELECT id, report FROM reports WHERE owner = %s ORDER BY created DESC", (owner,)))
    scans = []
    for scan_id, text in rows:
        report = json.loads(text)
        del report["findings"]
        scans.append({"id": scan_id, **report})
    return scans


def delete_report(owner, scan_id):
    """Returns False if there was nothing to delete."""
    return run(("DELETE FROM reports WHERE id = %s AND owner = %s", (scan_id, owner))) == 1
