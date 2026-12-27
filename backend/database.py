"""Saves reports in a small SQLite file."""

import json
import os
import sqlite3
import uuid
from contextlib import closing
from pathlib import Path

DATABASE = os.environ.get("SENTRA_DATABASE", str(Path(__file__).parent / "sentra.db"))


def connect():
    connection = sqlite3.connect(DATABASE)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS scans (id TEXT PRIMARY KEY, owner TEXT NOT NULL, report TEXT NOT NULL)"
    )
    return connection


def save_report(owner, report):
    scan_id = str(uuid.uuid4())
    with closing(connect()) as connection, connection:
        connection.execute("INSERT INTO scans VALUES (?, ?, ?)", (scan_id, owner, json.dumps(report)))
    return scan_id


def get_report(owner, scan_id):
    with closing(connect()) as connection:
        row = connection.execute(
            "SELECT report FROM scans WHERE id = ? AND owner = ?", (scan_id, owner)
        ).fetchone()
    return json.loads(row[0]) if row else None


def get_scans(owner):
    """The rows of the My scans list, newest first."""
    with closing(connect()) as connection:
        rows = connection.execute(
            "SELECT id, report FROM scans WHERE owner = ? ORDER BY rowid DESC", (owner,)
        ).fetchall()
    scans = []
    for scan_id, text in rows:
        report = json.loads(text)
        del report["findings"]
        scans.append({"id": scan_id, **report})
    return scans


def delete_report(owner, scan_id):
    """Returns False if there was nothing to delete."""
    with closing(connect()) as connection, connection:
        result = connection.execute("DELETE FROM scans WHERE id = ? AND owner = ?", (scan_id, owner))
    return result.rowcount == 1
