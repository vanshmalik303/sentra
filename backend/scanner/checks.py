"""The security checks. Each one reads the app's AndroidManifest.xml and returns a list of findings."""

ANDROID = "{http://schemas.android.com/apk/res/android}"
OLDEST_SAFE_SDK = 24  # Android 7


def run_checks(manifest):
    findings = []
    for check in ALL_CHECKS:
        findings += check(manifest)
    return findings


def get(element, name):
    """Read an android: attribute. Returns None if it is not there."""
    return element.get(ANDROID + name)


# shortcut: a value kept in resources (like @bool/debug) is not looked up, add that if real apps use it
def check_debug_mode(manifest):
    if get(manifest.find("application"), "debuggable") != "true":
        return []
    return [{
        "id": "debug-mode",
        "title": "Debug mode is on",
        "severity": "high",
        "affectedPart": "Whole app",
        "proof": 'android:debuggable="true"',
        "whyItMatters": "Someone with access to the phone can connect a debugger and read the app's private data while it runs.",
        "howToFix": "Remove android:debuggable from the manifest and publish a release build.",
        "owaspGroup": "M8: Security Misconfiguration",
    }]


# shortcut: backup rule files are not read, so an app that leaves out its private files is still reported
def check_backup(manifest):
    setting = get(manifest.find("application"), "allowBackup")
    if setting is None:
        proof = "android:allowBackup is not set, and Android allows backups by default"
    elif setting == "true":
        proof = 'android:allowBackup="true"'
    else:
        return []
    return [{
        "id": "backup-allowed",
        "title": "App data can be copied through backups",
        "severity": "medium",
        "affectedPart": "Whole app",
        "proof": proof,
        "whyItMatters": "Saved logins or other private data could end up in a backup and be read outside the app.",
        "howToFix": 'Set android:allowBackup="false", or leave private files out of the backup.',
        "owaspGroup": "M9: Insecure Data Storage",
    }]


def check_old_android(manifest):
    uses_sdk = manifest.find("uses-sdk")
    min_sdk = None if uses_sdk is None else get(uses_sdk, "minSdkVersion")

    if min_sdk is None:
        proof = "android:minSdkVersion is not set, so every Android version is allowed"
    elif min_sdk.isdecimal() and int(min_sdk) < OLDEST_SAFE_SDK:
        proof = f'android:minSdkVersion="{min_sdk}"'
    else:  # A name instead of a number means a preview of a new Android version.
        return []
    return [{
        "id": "old-android",
        "title": "Very old Android versions are supported",
        "severity": "low",
        "affectedPart": "Whole app",
        "proof": proof,
        "whyItMatters": "Android versions before 7 no longer get security updates, so their known problems stay open.",
        "howToFix": f"Raise minSdkVersion to {OLDEST_SAFE_SDK} or higher.",
        "owaspGroup": "M8: Security Misconfiguration",
    }]


ALL_CHECKS = [check_debug_mode, check_backup, check_old_android]
