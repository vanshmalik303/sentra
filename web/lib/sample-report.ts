import type { Report } from "./report";

// Demo Shop is a made-up app. We use it to show what a report looks like.
export const sampleReport: Report = {
  appName: "Demo Shop",
  packageName: "com.example.demoshop",
  version: "1.4.0",
  scannedAt: "2026-12-27",
  score: 51, // 100 - 15 - 15 (high) - 8 - 8 (medium) - 3 (low)
  findings: [
    {
      id: "debug-mode",
      title: "Debug mode is on",
      severity: "high",
      affectedPart: "Whole app",
      proof: 'android:debuggable="true"',
      whyItMatters:
        "Someone with access to the phone can connect a debugger and read the app's private data while it runs.",
      howToFix: "Remove android:debuggable from the manifest and publish a release build.",
      owaspGroup: "M8: Security Misconfiguration",
    },
    {
      id: "unencrypted-http",
      title: "Unencrypted HTTP is allowed",
      severity: "high",
      affectedPart: "Whole app",
      proof: 'android:usesCleartextTraffic="true"',
      whyItMatters: "Someone on the same Wi-Fi could read or change data that is sent over HTTP.",
      howToFix: 'Set android:usesCleartextTraffic="false" and use HTTPS for every request.',
      owaspGroup: "M5: Insecure Communication",
    },
    {
      id: "open-to-other-apps",
      title: "Other apps can open a private screen",
      severity: "medium",
      affectedPart: "com.example.demoshop.OrderActivity",
      proof: '<activity android:name=".OrderActivity" android:exported="true" />',
      whyItMatters: "A harmful app on the same phone could open this screen and skip the normal steps.",
      howToFix: 'Set android:exported="false" if other apps do not need this screen.',
      owaspGroup: "M8: Security Misconfiguration",
    },
    {
      id: "backup-allowed",
      title: "App data can be copied through backups",
      severity: "medium",
      affectedPart: "Whole app",
      proof: 'android:allowBackup="true"',
      whyItMatters: "Saved logins or orders could end up in a backup and be read outside the app.",
      howToFix: 'Set android:allowBackup="false", or leave private files out of the backup.',
      owaspGroup: "M9: Insecure Data Storage",
    },
    {
      id: "old-android",
      title: "Very old Android versions are supported",
      severity: "low",
      affectedPart: "Whole app",
      proof: 'android:minSdkVersion="21"',
      whyItMatters: "Android 5 no longer gets security updates, so its known problems stay open.",
      howToFix: "Raise minSdkVersion to 24 or higher.",
      owaspGroup: "M8: Security Misconfiguration",
    },
    {
      id: "sensitive-permissions",
      title: "The app asks for sensitive permissions",
      severity: "info",
      affectedPart: "Permissions",
      proof: "CAMERA, READ_CONTACTS",
      whyItMatters: "If the app is attacked, these permissions give access to more private data.",
      howToFix: "Remove every permission that the app does not need.",
      owaspGroup: "M6: Inadequate Privacy Controls",
    },
  ],
};
