import pytest
from lxml import etree

from scanner.checks import run_checks

SAFE_APP = 'android:allowBackup="false"'
SAFE_SDK = '<uses-sdk android:minSdkVersion="24" />'


def find_ids(app=SAFE_APP, sdk=SAFE_SDK):
    manifest = etree.fromstring(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        f"{sdk}<application {app} /></manifest>"
    )
    return [finding["id"] for finding in run_checks(manifest)]


def test_a_safe_app_has_no_findings():
    assert find_ids() == []


@pytest.mark.parametrize("value, expected", [("true", ["debug-mode"]), ("false", [])])
def test_debug_mode(value, expected):
    assert find_ids(app=f'{SAFE_APP} android:debuggable="{value}"') == expected


@pytest.mark.parametrize("app", ['android:allowBackup="true"', ""])
def test_backup_is_reported_when_on_or_not_set(app):
    assert find_ids(app=app) == ["backup-allowed"]


@pytest.mark.parametrize("sdk", ['<uses-sdk android:minSdkVersion="23" />', "<uses-sdk />", ""])
def test_old_android_is_reported_when_low_or_not_set(sdk):
    assert find_ids(sdk=sdk) == ["old-android"]


def test_a_preview_android_version_is_not_old():
    assert find_ids(sdk='<uses-sdk android:minSdkVersion="Baklava" />') == []
