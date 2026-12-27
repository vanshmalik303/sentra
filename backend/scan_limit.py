"""Stops one visitor from keeping the scanner busy, and keeps Sentra inside Vercel's free limits."""

import time

import database

MAX_SCANS_AN_HOUR = 10  # For one visitor.
# For everyone together. Vercel locks the file storage for 30 days after 2,000 operations in a month,
# and each scan uses two.
MAX_SCANS_A_DAY = 30
ONE_HOUR = 60 * 60
ONE_DAY = 24 * ONE_HOUR


# shortcut: two scans at the same moment can both take the last place, lock the table if that ever matters
def get_refusal(visitor):
    """Counts this scan and returns None, or returns the reason why it cannot start."""
    now = time.time()
    [(today, by_visitor)] = database.run(
        ("DELETE FROM scan_times WHERE moment <= %s", (now - ONE_DAY,)),
        (
            "SELECT COUNT(*), COUNT(CASE WHEN visitor = %s AND moment > %s THEN 1 END) FROM scan_times",
            (visitor, now - ONE_HOUR),
        ),
    )
    if by_visitor >= MAX_SCANS_AN_HOUR:
        return "You have used all your scans for now. Please try again in an hour."
    if today >= MAX_SCANS_A_DAY:
        return "Sentra has done all its scans for today. Please try again tomorrow."

    database.run(("INSERT INTO scan_times VALUES (%s, %s)", (visitor, now)))
    return None
