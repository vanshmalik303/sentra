"""Stops one visitor from keeping the scanner busy for everyone else."""

import time

MAX_SCANS = 10
ONE_HOUR = 60 * 60

# shortcut: kept in memory, so a restart clears it, move it to the database if the API runs more than once
scan_times = {}


def may_scan(visitor):
    """Counts this scan and returns True, or returns False if the visitor has used up this hour."""
    now = time.monotonic()
    for name, times in list(scan_times.items()):
        scan_times[name] = [moment for moment in times if now - moment < ONE_HOUR]
        if not scan_times[name]:
            del scan_times[name]

    times = scan_times.setdefault(visitor, [])
    if len(times) >= MAX_SCANS:
        return False
    times.append(now)
    return True
