"""Scan an APK from the Terminal.  Usage: python scan.py app.apk"""

import sys
from pathlib import Path

from scanner.open_apk import BadApkError, get_app_info, open_apk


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


if __name__ == "__main__":
    main()
