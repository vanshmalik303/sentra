"""The security checks. Each one reads the app's AndroidManifest.xml and returns a list of findings."""

ANDROID = "{http://schemas.android.com/apk/res/android}"
OLDEST_SAFE_SDK = 24  # Android 7
HTTP_OFF_SDK = 28  # Apps made for Android 9 or higher do not allow HTTP by default.
THIS_PHONE = {"localhost", "127.0.0.1", "10.0.2.2"}  # Traffic to these never leaves the phone.

# Permissions that reach private data or give an app unusual power over the phone.
SENSITIVE_PERMISSIONS = {
    "ACCESS_BACKGROUND_LOCATION", "ACCESS_COARSE_LOCATION", "ACCESS_FINE_LOCATION",
    "ANSWER_PHONE_CALLS", "BLUETOOTH_SCAN", "BODY_SENSORS", "BODY_SENSORS_BACKGROUND",
    "CALL_PHONE", "CAMERA", "GET_ACCOUNTS", "MANAGE_EXTERNAL_STORAGE", "PROCESS_OUTGOING_CALLS",
    "QUERY_ALL_PACKAGES", "READ_CALENDAR", "READ_CALL_LOG", "READ_CONTACTS", "READ_EXTERNAL_STORAGE",
    "READ_MEDIA_AUDIO", "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO", "READ_PHONE_NUMBERS",
    "READ_PHONE_STATE", "READ_SMS", "RECEIVE_MMS", "RECEIVE_SMS", "RECORD_AUDIO",
    "REQUEST_INSTALL_PACKAGES", "SEND_SMS", "SYSTEM_ALERT_WINDOW", "WRITE_CALENDAR",
    "WRITE_CALL_LOG", "WRITE_CONTACTS", "WRITE_EXTERNAL_STORAGE", "WRITE_SETTINGS",
}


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


# shortcut: backup rule files are not read, only noticed, read them if people need to know what they allow
def check_backup(manifest):
    app = manifest.find("application")
    setting = get(app, "allowBackup")
    if setting is None:
        proof = "android:allowBackup is not set, and Android allows backups by default"
    elif setting == "true":
        proof = 'android:allowBackup="true"'
    else:
        return []

    severity = "medium"
    if any((get(app, name) or "").startswith("@") for name in ("fullBackupContent", "dataExtractionRules")):
        severity = "low"
        proof += ". The app has its own backup rules, so check that they leave out private files"
    return [{
        "id": "backup-allowed",
        "title": "App data can be copied through backups",
        "severity": severity,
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
    on_by_default = get_target_sdk(manifest) < HTTP_OFF_SDK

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


def check_open_parts(manifest):
    """Finds the parts of the app (screens, services and so on) that every other app can use."""
    app = manifest.find("application")
    target_sdk = get_target_sdk(manifest)
    open_parts = [
        part
        for part in app.iterchildren("activity", "activity-alias", "service", "receiver", "provider")
        if is_open(part, target_sdk) and not is_protected(part, app) and not is_start_screen(part)
    ]
    stores = [get(part, "name") or "(no name)" for part in open_parts if part.tag == "provider"]
    others = [f'{get(part, "name") or "(no name)"} ({part.tag})' for part in open_parts if part.tag != "provider"]

    findings = []
    if stores:
        findings.append({
            "id": "open-data",
            "title": "Other apps can reach the app's stored data",
            "severity": "high",
            "affectedPart": ", ".join(stores),
            "proof": f"{len(stores)} content provider(s) can be used by any app without a permission",
            "whyItMatters": "A harmful app on the same phone could read or change the data these providers share.",
            "howToFix": 'Set android:exported="false", or protect the provider with a permission.',
            "owaspGroup": "M8: Security Misconfiguration",
        })
    if others:
        findings.append({
            "id": "open-to-other-apps",
            "title": "Other apps can open parts of this app",
            "severity": "medium",
            "affectedPart": ", ".join(others),
            "proof": f"{len(others)} part(s) can be used by any app without a permission",
            "whyItMatters": "A harmful app on the same phone could open these directly and skip the normal steps. Some may be open on purpose, so check each one.",
            "howToFix": 'Set android:exported="false" if other apps do not need the part. Otherwise protect it with a permission.',
            "owaspGroup": "M8: Security Misconfiguration",
        })
    return findings


def is_open(part, target_sdk):
    if get(part, "enabled") == "false":
        return False
    exported = get(part, "exported")
    if exported is not None:
        return exported == "true"
    # It is not written in the manifest, so we use Android's default.
    if part.tag == "provider":
        return target_sdk < 17
    return part.find("intent-filter") is not None


# shortcut: any permission counts as protection, check how strict it is if weak ones turn up in real apps
def is_protected(part, app):
    permission = get(part, "permission") or get(app, "permission")
    if part.tag == "provider":
        can_read = get(part, "readPermission") or permission
        can_write = get(part, "writePermission") or permission
        return bool(can_read and can_write)
    return bool(permission)


def is_start_screen(part):
    """The screen that opens from the home screen must be open to other apps, so it is not a problem."""
    launchers = {"android.intent.category.LAUNCHER", "android.intent.category.LEANBACK_LAUNCHER"}  # Phone and TV.
    for intent_filter in part.findall("intent-filter"):
        names = {get(item, "name") for item in intent_filter}
        if "android.intent.action.MAIN" in names and names & launchers:
            return True
    return False


def check_permissions(manifest):
    requested = {
        (get(item, "name") or "").removeprefix("android.permission.")
        for item in manifest.iterchildren("uses-permission", "uses-permission-sdk-23")
    }
    found = sorted(requested & SENSITIVE_PERMISSIONS)
    if not found:
        return []
    return [{
        "id": "sensitive-permissions",
        "title": "The app asks for sensitive permissions",
        "severity": "info",
        "affectedPart": "Permissions",
        "proof": ", ".join(found),
        "whyItMatters": "If the app is attacked, these permissions give access to more private data or more control of the phone.",
        "howToFix": "Remove every permission that the app does not need.",
        "owaspGroup": "M6: Inadequate Privacy Controls",
    }]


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


def get_target_sdk(manifest):
    uses_sdk = manifest.find("uses-sdk")
    if uses_sdk is None:
        return 1
    target_sdk = get(uses_sdk, "targetSdkVersion") or get(uses_sdk, "minSdkVersion") or "1"
    # A name instead of a number means a preview, which is newer than every number.
    return int(target_sdk) if target_sdk.isdecimal() else 10_000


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


ALL_CHECKS = [check_debug_mode, check_backup, check_old_android, check_open_parts, check_permissions]
