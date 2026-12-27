"""Opens an APK safely. The app is only read, never installed or run."""

import zipfile

from androguard.core.apk import APK
from androguard.core.axml import AXMLPrinter
from loguru import logger

from scanner.checks import ANDROID

ONE_MB = 1024 * 1024
MAX_UNPACKED_SIZE = 500 * ONE_MB

logger.disable("androguard")  # Androguard prints a lot of messages that we do not need.


class BadApkError(Exception):
    """The file cannot be scanned. The message is written for the user."""


def open_apk(path):
    check_zip_file(path)

    try:
        apk = APK(path)
    except Exception as error:  # A broken file can fail in many ways inside Androguard.
        raise BadApkError("This APK is damaged and cannot be read.") from error

    if not apk.is_valid_APK():
        raise BadApkError("This APK is damaged and cannot be read.")
    if apk.get_android_manifest_xml().find("application") is None:
        raise BadApkError("This APK has no app inside it.")
    return apk


def check_zip_file(path):
    """An APK is a ZIP file, so we check that first, before unpacking anything."""
    if not zipfile.is_zipfile(path):
        raise BadApkError("This file is not an APK.")

    try:
        with zipfile.ZipFile(path) as zip_file:
            files = zip_file.infolist()
    # Broken version numbers and file names raise the last two.
    except (zipfile.BadZipFile, NotImplementedError, UnicodeDecodeError) as error:
        raise BadApkError("This APK is damaged and cannot be read.") from error

    file_names = [file.filename for file in files]
    if "AndroidManifest.xml" not in file_names:
        raise BadApkError("This file is not an APK. It has no AndroidManifest.xml.")

    # A small ZIP file can unpack into a huge one and fill the memory.
    # shortcut: a file can lie about its unpacked size, the memory limit in task 15 stops those
    unpacked_size = sum(file.file_size for file in files)
    if unpacked_size > MAX_UNPACKED_SIZE:
        raise BadApkError("This APK is too big when it is unpacked.")


def get_network_rules(apk):
    """Read the app's network security file. Returns None if there is none, or if it cannot be read."""
    link = apk.get_android_manifest_xml().find("application").get(ANDROID + "networkSecurityConfig")
    if link is None:
        return None

    try:
        # The link looks like "@7F150003", the number of a file inside the APK.
        # shortcut: only the first version of the file is read, read them all if apps vary it by Android version
        _, file_name = apk.get_android_resources().get_resolved_res_configs(int(link[1:], 16))[0]
        rules = AXMLPrinter(apk.get_file(file_name)).get_xml_obj()
    except Exception:  # A broken file should not stop the whole scan.
        return None
    return rules if rules is not None and rules.tag == "network-security-config" else None


def get_app_info(apk):
    # These names match the Report type in web/lib/report.ts.
    return {
        "appName": get_app_name(apk),
        "packageName": apk.get_package(),
        "version": apk.get_androidversion_name() or "unknown",
    }


def get_app_name(apk):
    try:
        name = apk.get_app_name()
    except Exception:  # A strange name should not stop the whole scan.
        name = ""

    # A name that starts with "@" is only a link to the real name, which could not be found.
    if not name or name.startswith("@"):
        return apk.get_package()
    return name
