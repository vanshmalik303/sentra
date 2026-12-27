import json

from lxml import etree

from scanner import report
from scanner.report import get_score, scan_apk


class FakeApk:
    def get_android_manifest_xml(self):
        return etree.fromstring(
            '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
            '<uses-sdk android:minSdkVersion="21" android:targetSdkVersion="35" />'
            '<uses-permission android:name="android.permission.CAMERA" />'
            '<application android:debuggable="true" /></manifest>'
        )

    def get_app_name(self):
        return "Demo"

    def get_package(self):
        return "com.example.demo"

    def get_androidversion_name(self):
        return "1.0"

    def get_files(self):
        return []

    def is_signed_v2(self):
        return True

    def get_certificates(self):
        return []

    is_signed_v1 = is_signed_v3 = is_signed_v31 = is_signed_v2


def test_the_report_is_complete_and_sorted(monkeypatch):
    monkeypatch.setattr(report, "open_apk", lambda path: FakeApk())
    result = scan_apk("demo.apk")

    assert set(result) == {"appName", "packageName", "version", "scannedAt", "score", "findings"}
    assert [finding["id"] for finding in result["findings"]] == [
        "debug-mode", "backup-allowed", "old-android", "sensitive-permissions",
    ]
    assert result["score"] == 74  # 100 - 15 (high) - 8 (medium) - 3 (low)
    assert set(result["findings"][0]) == {
        "id", "title", "severity", "affectedPart", "proof", "whyItMatters", "howToFix", "owaspGroup",
    }
    json.dumps(result)  # The website gets the report as JSON.


def test_the_score_never_goes_below_zero():
    assert get_score([]) == 100
    assert get_score([{"severity": "critical"}] * 5) == 0
