import pytest
from lxml import etree

from scanner.checks import run_checks

SAFE_APP = 'android:allowBackup="false"'
SAFE_SDK = '<uses-sdk android:minSdkVersion="24" android:targetSdkVersion="35" />'


def find(app=SAFE_APP, sdk=SAFE_SDK, network_rules=None, parts=""):
    manifest = etree.fromstring(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
        f"{sdk}<application {app}>{parts}</application></manifest>"
    )
    return run_checks(manifest, network_rules)


def find_ids(**parts):
    return [finding["id"] for finding in find(**parts)]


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
    assert "old-android" in find_ids(sdk=sdk)


def test_a_preview_android_version_is_not_old():
    assert find_ids(sdk='<uses-sdk android:minSdkVersion="Baklava" />') == []


OLD_TARGET = '<uses-sdk android:minSdkVersion="24" android:targetSdkVersion="27" />'


@pytest.mark.parametrize(
    "setting, sdk, expected",
    [
        ('android:usesCleartextTraffic="true"', SAFE_SDK, ["unencrypted-http"]),
        ('android:usesCleartextTraffic="false"', OLD_TARGET, []),
        ("", OLD_TARGET, ["unencrypted-http"]),
        ("", SAFE_SDK, []),
    ],
)
def test_http_without_a_network_file(setting, sdk, expected):
    assert find_ids(app=f"{SAFE_APP} {setting}", sdk=sdk) == expected


def find_with_rules(rules, sdk=SAFE_SDK):
    # The manifest allows HTTP here, to prove that the file wins.
    app = f'{SAFE_APP} android:usesCleartextTraffic="true" android:networkSecurityConfig="@7F150003"'
    if rules is not None:
        rules = etree.fromstring(f"<network-security-config>{rules}</network-security-config>")
    return [(f["id"], f["severity"], f["affectedPart"]) for f in find(app=app, sdk=sdk, network_rules=rules)]


def test_the_network_file_wins_over_the_manifest():
    assert find_with_rules("") == []
    assert find_with_rules("", sdk=OLD_TARGET) == [("unencrypted-http", "high", "Whole app")]


def test_http_for_every_website():
    rules = '<base-config cleartextTrafficPermitted="true" />'
    assert find_with_rules(rules) == [("unencrypted-http", "high", "Whole app")]


def test_http_for_some_domains():
    rules = """
        <domain-config cleartextTrafficPermitted="true">
            <domain>old.example.com</domain>
            <domain>localhost</domain>
            <domain-config><domain>inner.example.com</domain></domain-config>
            <domain-config cleartextTrafficPermitted="false"><domain>safe.example.com</domain></domain-config>
        </domain-config>
        <domain-config><domain>normal.example.com</domain></domain-config>
    """
    assert find_with_rules(rules) == [("unencrypted-http", "medium", "inner.example.com, old.example.com")]


def test_http_only_inside_the_phone_is_fine():
    rules = '<domain-config cleartextTrafficPermitted="true"><domain>localhost</domain></domain-config>'
    assert find_with_rules(rules) == []


def test_says_so_when_the_network_file_cannot_be_read():
    assert find_with_rules(None) == [("network-rules-not-read", "info", "Whole app")]


FILTER = '<intent-filter><action android:name="com.example.OPEN" /></intent-filter>'
START_FILTER = """<intent-filter>
    <action android:name="android.intent.action.MAIN" />
    <category android:name="android.intent.category.LAUNCHER" />
</intent-filter>"""
VERY_OLD_TARGET = '<uses-sdk android:minSdkVersion="24" android:targetSdkVersion="16" />'


@pytest.mark.parametrize(
    "part, expected",
    [
        ('<activity android:name="A" android:exported="true" />', ["open-to-other-apps"]),
        ('<activity android:name="A" android:exported="false" />', []),
        ('<activity android:name="A" />', []),
        (f'<service android:name="S">{FILTER}</service>', ["open-to-other-apps"]),
        (f'<activity android:name="Start" android:exported="true">{START_FILTER}</activity>', []),
        ('<receiver android:name="R" android:exported="true" android:permission="p" />', []),
        ('<service android:name="S" android:exported="true" android:enabled="false" />', []),
        ('<provider android:name="P" android:exported="true" />', ["open-data"]),
        ('<provider android:name="P" android:exported="true" android:readPermission="p" />', ["open-data"]),
        ('<provider android:name="P" />', []),
    ],
)
def test_parts_open_to_other_apps(part, expected):
    assert find_ids(parts=part) == expected


def test_providers_were_open_by_default_in_very_old_apps():
    assert "open-data" in find_ids(parts='<provider android:name="P" />', sdk=VERY_OLD_TARGET)


def test_open_parts_share_one_finding_that_names_them():
    parts = '<activity android:name="A" android:exported="true" /><service android:name="S" android:exported="true" />'
    [finding] = find(parts=parts)
    assert finding["affectedPart"] == "A (activity), S (service)"


def test_sensitive_permissions_are_listed_once():
    permissions = """
        <uses-permission android:name="android.permission.INTERNET" />
        <uses-permission android:name="android.permission.CAMERA" />
        <uses-permission-sdk-23 android:name="android.permission.CAMERA" />
        <uses-permission android:name="android.permission.READ_SMS" />
        <uses-permission android:name="com.example.CAMERA" />
    """
    [finding] = find(sdk=SAFE_SDK + permissions)
    assert (finding["id"], finding["proof"]) == ("sensitive-permissions", "CAMERA, READ_SMS")


def test_normal_permissions_are_fine():
    assert find_ids(sdk=SAFE_SDK + '<uses-permission android:name="android.permission.INTERNET" />') == []


def test_backup_is_a_smaller_problem_when_the_app_has_its_own_rules():
    [finding] = find(app='android:allowBackup="true" android:dataExtractionRules="@7F140000"')
    assert (finding["id"], finding["severity"]) == ("backup-allowed", "low")
    [finding] = find(app='android:allowBackup="true" android:fullBackupContent="true"')
    assert finding["severity"] == "medium"


def test_the_start_screen_on_a_tv_is_fine():
    tv_filter = START_FILTER.replace("category.LAUNCHER", "category.LEANBACK_LAUNCHER")
    assert find_ids(parts=f'<activity android:name="Tv" android:exported="true">{tv_filter}</activity>') == []
