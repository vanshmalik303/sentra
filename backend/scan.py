"""Scan an APK from the Terminal.  Usage: python scan.py app.apk"""

import sys
from pathlib import Path

from scanner.open_apk import BadApkError
from scanner.report import scan_apk


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python scan.py app.apk")

    path = sys.argv[1]
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")

    try:
        report = scan_apk(path)
    except BadApkError as error:
        sys.exit(str(error))

    print(f"App:     {report['appName']}")
    print(f"Package: {report['packageName']}")
    print(f"Version: {report['version']}")
    print(f"Score:   {report['score']} out of 100")
    print(f"\nProblems found: {len(report['findings'])}")
    for finding in report["findings"]:
        print(f"\n[{finding['severity'].upper()}] {finding['title']}")
        print(f"  Where: {finding['affectedPart']}")
        print(f"  Proof: {finding['proof']}")
        print(f"  Fix:   {finding['howToFix']}")


if __name__ == "__main__":
    main()
