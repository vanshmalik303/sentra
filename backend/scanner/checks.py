"""The security checks. Each one reads the app's AndroidManifest.xml and returns a list of findings."""

ANDROID = "{http://schemas.android.com/apk/res/android}"
OLDEST_SAFE_SDK = 24  # Android 7
HTTP_OFF_SDK = 28  # Apps made for Android 9 or higher do not allow HTTP by default.
THIS_PHONE = {"localhost", "127.0.0.1", "10.0.2.2"}  # Traffic to these never leaves the phone.


def run_checks(manifest, network_rules):
    findings = []
    for check in ALL_CHECKS:
        findings += check(manifest)
    return findings + check_http(manifest, network_rules)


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


def check_http(manifest, network_rules):
    """Android 7 and higher follow the network security file, and ignore the manifest setting if there is one."""
    app = manifest.find("application")
    on_by_default = is_http_on_by_default(manifest)

    if get(app, "networkSecurityConfig") is None:
        setting = get(app, "usesCleartextTraffic")
        if setting == "true":
            return [make_http_finding("high", "Whole app", 'android:usesCleartextTraffic="true"')]
        if setting is None and on_by_default:
            return [make_http_finding("high", "Whole app", "HTTP is not turned off, and it is on by default for this app")]
        return []

    if network_rules is None:
        return [{
            "id": "network-rules-not-read",
            "title": "The network rules could not be read",
            "severity": "info",
            "affectedPart": "Whole app",
            "proof": f'android:networkSecurityConfig="{get(app, "networkSecurityConfig")}"',
            "whyItMatters": "The app has its own network rules, and they may allow unencrypted HTTP.",
            "howToFix": "Open the network security file and check that cleartextTrafficPermitted is not true.",
            "owaspGroup": "M5: Insecure Communication",
        }]

    base = network_rules.find("base-config")
    http_allowed = on_by_default if base is None else allows_http(base, on_by_default)
    if http_allowed:
        return [make_http_finding("high", "Whole app", "The network security file allows HTTP for every website")]

    domains = sorted(set(find_http_domains(network_rules, http_allowed)) - THIS_PHONE)
    if domains:
        names = ", ".join(domains)
        return [make_http_finding("medium", names, f"The network security file allows HTTP for {names}")]
    return []


def make_http_finding(severity, affected_part, proof):
    return {
        "id": "unencrypted-http",
        "title": "Unencrypted HTTP is allowed",
        "severity": severity,
        "affectedPart": affected_part,
        "proof": proof,
        "whyItMatters": "Someone on the same Wi-Fi could read or change data that is sent over HTTP.",
        "howToFix": "Turn off cleartext traffic in the manifest and the network security file, and use HTTPS for every request.",
        "owaspGroup": "M5: Insecure Communication",
    }


def is_http_on_by_default(manifest):
    uses_sdk = manifest.find("uses-sdk")
    if uses_sdk is None:
        return True
    target_sdk = get(uses_sdk, "targetSdkVersion") or get(uses_sdk, "minSdkVersion") or "1"
    return target_sdk.isdecimal() and int(target_sdk) < HTTP_OFF_SDK


def allows_http(rules, inherited):
    setting = rules.get("cleartextTrafficPermitted")
    return inherited if setting is None else setting == "true"


def find_http_domains(rules, inherited):
    """A group of domains can hold smaller groups, which follow the outer group unless they say otherwise."""
    domains = []
    for group in rules.findall("domain-config"):
        http_allowed = allows_http(group, inherited)
        if http_allowed:
            domains += [(domain.text or "").strip().lower() for domain in group.findall("domain")]
        domains += find_http_domains(group, http_allowed)
    return domains


ALL_CHECKS = [check_debug_mode, check_backup, check_old_android]
