"""Runs every check on an APK and builds the full report."""

from datetime import datetime, timezone

from scanner.checks import run_checks
from scanner.open_apk import get_app_info, get_network_rules, open_apk
from scanner.secrets import check_secrets
from scanner.signing import check_signing

# The points a finding takes away, with the worst problems first.
POINTS = {"critical": 30, "high": 15, "medium": 8, "low": 3, "info": 0}


def scan_apk(path):
    """Returns a report that matches the Report type in web/lib/report.ts."""
    apk = open_apk(path)
    findings = run_checks(apk.get_android_manifest_xml(), get_network_rules(apk))
    findings += check_secrets(apk) + check_signing(apk)
    findings.sort(key=lambda finding: list(POINTS).index(finding["severity"]))
    return {
        **get_app_info(apk),
        "scannedAt": datetime.now(timezone.utc).date().isoformat(),
        "score": get_score(findings),
        "findings": findings,
    }


def get_score(findings):
    return max(0, 100 - sum(POINTS[finding["severity"]] for finding in findings))
