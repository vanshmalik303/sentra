"""Looks for passwords and API keys left inside the app's files."""

import re

# Each pattern has a fixed start or shape, so ordinary text is not reported by mistake.
SECRETS = {
    "AWS access key": rb"(?:AKIA|ASIA)[0-9A-Z]{16}",
    "Stripe secret key": rb"[sr]k_live_[0-9A-Za-z]{20,}",
    "GitHub token": rb"gh[pousr]_[0-9A-Za-z]{36}|github_pat_[0-9A-Za-z_]{80,}",
    "Slack token": rb"xox[abprs]-[0-9]{6,}-[0-9A-Za-z-]{10,}",
    "Google client secret": rb"GOCSPX-[0-9A-Za-z_-]{28}",
    "SendGrid key": rb"SG\.[0-9A-Za-z_-]{22}\.[0-9A-Za-z_-]{43}",
    "Anthropic key": rb"sk-ant-[0-9A-Za-z_-]{40,}",
    "OpenAI key": rb"sk-(?:proj-|svcacct-)?[0-9A-Za-z_-]{20,}T3BlbkFJ[0-9A-Za-z_-]{20,}",
    # The key itself must follow, because many libraries hold only the first line as text.
    "Private key": rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----(?:\s|\\[rn])*[0-9A-Za-z+/]{40}",
    "Password in a web address": rb"https?://[0-9A-Za-z._-]{1,64}:[^\s/:@\"'<>{}$%\x00-\x1f\x7f-\xff]{4,64}@[0-9A-Za-z-]+\.[0-9A-Za-z.-]+",
}
GOOGLE_API_KEY = {"Google API key": rb"AIza[0-9A-Za-z_-]{35}"}


def check_secrets(apk):
    secrets, google_keys = set(), set()
    for file_name in apk.get_files():
        try:
            content = apk.get_file(file_name)
        except Exception:  # One broken file should not stop the whole scan.
            continue
        if file_name.endswith((".arsc", ".xml")):
            content += content.replace(b"\0", b"")  # Text here can have an empty byte after each letter.
        secrets |= find_matches(SECRETS, file_name, content)
        google_keys |= find_matches(GOOGLE_API_KEY, file_name, content)

    findings = []
    if secrets:
        findings.append({
            "id": "secrets-in-app",
            "title": "Passwords or secret keys are inside the app",
            "severity": "critical",
            "affectedPart": list_files(secrets),
            "proof": list_proof(secrets),
            "whyItMatters": "Anyone can unpack the app, copy these keys and use the accounts they belong to.",
            "howToFix": "Cancel these keys now and make new ones. Keep the new ones on your server, never in the app.",
            "owaspGroup": "M1: Improper Credential Usage",
        })
    if google_keys:
        findings.append({
            "id": "google-api-key",
            "title": "A Google API key is inside the app",
            "severity": "low",
            "affectedPart": list_files(google_keys),
            "proof": list_proof(google_keys),
            "whyItMatters": "This is normal for services like Maps and Firebase, but without limits anyone can use the key and you may pay for it.",
            "howToFix": "In the Google Cloud console, limit the key to your app and to the services it needs.",
            "owaspGroup": "M1: Improper Credential Usage",
        })
    return findings


def find_matches(patterns, file_name, content):
    return {
        (kind, hide(match), file_name)
        for kind, pattern in patterns.items()
        for match in re.findall(pattern, content)
    }


def hide(secret):
    """Reports are saved and shared, so they must never hold the whole secret."""
    return secret[:8].decode("ascii", "replace") + "..."


def list_files(matches):
    return ", ".join(sorted({file_name for _, _, file_name in matches}))


def list_proof(matches):
    return ", ".join(f"{kind} {start} in {file_name}" for kind, start, file_name in sorted(matches))
