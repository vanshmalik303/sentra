"""Scan an APK from the Terminal.  Usage: python scan.py app.apk"""

import sys
from pathlib import Path

from scanner.checks import run_checks
from scanner.open_apk import BadApkError, get_app_info, get_network_rules, open_apk
from scanner.secrets import check_secrets
from scanner.signing import check_signing


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python scan.py app.apk")

    path = sys.argv[1]
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")

    try:
        apk = open_apk(path)
    except BadApkError as error:
        sys.exit(str(error))

    app = get_app_info(apk)
    print(f"App:     {app['appName']}")
    print(f"Package: {app['packageName']}")
    print(f"Version: {app['version']}")

    findings = run_checks(apk.get_android_manifest_xml(), get_network_rules(apk)) + check_secrets(apk) + check_signing(apk)
    print(f"\nProblems found: {len(findings)}")
    for finding in findings:
        print(f"\n[{finding['severity'].upper()}] {finding['title']}")
        print(f"  Proof: {finding['proof']}")
        print(f"  Fix:   {finding['howToFix']}")


if __name__ == "__main__":
    main()
