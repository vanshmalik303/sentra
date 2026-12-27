"""Checks how the app is signed. A signature proves who made the app and that nobody changed it."""


# shortcut: we see which signatures are there, not whether they are valid, use Google's apksigner if that is needed
def check_signing(apk):
    has_new_signature = apk.is_signed_v2() or apk.is_signed_v3() or apk.is_signed_v31()

    if not has_new_signature and not apk.is_signed_v1():
        return [make_finding(
            "not-signed", "The app is not signed", "high",
            "No signature was found in the APK",
            "Android refuses to install an unsigned app, and nobody can tell whether it was changed.",
            "Sign the release build with your own private key before you share it.",
        )]

    findings = []
    if is_signed_with_debug_key(apk):
        findings.append(make_finding(
            "debug-key", "The app is signed with a test key", "high",
            "The signing certificate is called Android Debug",
            "Test keys are not kept secret. Someone who has the key can make a harmful update that phones accept as yours.",
            "Make your own private release key and sign the app with it.",
        ))
    if not has_new_signature:
        findings.append(make_finding(
            "old-signature", "Only the old signature type is used", "medium",
            "Only signature version 1 was found",
            "On Android 5 to 8, someone can add harmful code to the app without breaking this signature.",
            "Turn on signature versions 2 and 3 in your build settings.",
        ))
    return findings


def is_signed_with_debug_key(apk):
    try:
        names = [certificate.subject.native.get("common_name") for certificate in apk.get_certificates()]
    except Exception:  # A strange certificate should not stop the whole scan.
        return False
    return "Android Debug" in names


def make_finding(finding_id, title, severity, proof, why_it_matters, how_to_fix):
    return {
        "id": finding_id,
        "title": title,
        "severity": severity,
        "affectedPart": "App signature",
        "proof": proof,
        "whyItMatters": why_it_matters,
        "howToFix": how_to_fix,
        "owaspGroup": "M7: Insufficient Binary Protections",
    }
