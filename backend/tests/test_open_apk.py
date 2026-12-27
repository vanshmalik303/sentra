import zipfile
from pathlib import Path

import pytest
from lxml import etree

from scanner import open_apk as scanner
from scanner.checks import ANDROID
from scanner.open_apk import BadApkError, get_app_info, get_network_rules, open_apk


def make_zip(path, files):
    with zipfile.ZipFile(path, "w") as zip_file:
        for name, content in files.items():
            zip_file.writestr(name, content)
    return str(path)


def test_refuses_a_file_that_is_not_a_zip(tmp_path):
    path = tmp_path / "photo.apk"
    path.write_text("I am not an APK")
    with pytest.raises(BadApkError, match="not an APK"):
        open_apk(str(path))


def test_refuses_an_empty_file(tmp_path):
    path = tmp_path / "empty.apk"
    path.write_text("")
    with pytest.raises(BadApkError, match="not an APK"):
        open_apk(str(path))


def test_refuses_a_zip_without_a_manifest(tmp_path):
    path = make_zip(tmp_path / "notes.apk", {"notes.txt": "hello"})
    with pytest.raises(BadApkError, match="no AndroidManifest.xml"):
        open_apk(path)


def test_refuses_a_damaged_manifest(tmp_path):
    path = make_zip(tmp_path / "damaged.apk", {"AndroidManifest.xml": "not a real manifest"})
    with pytest.raises(BadApkError, match="damaged"):
        open_apk(path)


def test_refuses_a_damaged_file_list(tmp_path):
    path = make_zip(tmp_path / "damaged.apk", {"AndroidManifest.xml": "x", "é.txt": "x"})
    good = Path(path).read_bytes()
    file_list = good.index(b"PK\x01\x02")

    wrong_version = bytearray(good)
    wrong_version[file_list + 6] = 99
    wrong_name = good[:file_list] + good[file_list:].replace("é".encode(), b"\xff\xff")

    for content in (wrong_version, wrong_name):
        Path(path).write_bytes(content)
        with pytest.raises(BadApkError, match="damaged"):
            open_apk(path)


def test_refuses_a_file_that_unpacks_too_big(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "MAX_UNPACKED_SIZE", 100)
    path = make_zip(tmp_path / "huge.apk", {"AndroidManifest.xml": "x", "big.txt": "0" * 101})
    with pytest.raises(BadApkError, match="too big"):
        open_apk(path)


def test_refuses_an_apk_without_an_app(tmp_path, monkeypatch):
    class ApkWithoutApp:
        def __init__(self, path):
            pass

        def is_valid_APK(self):
            return True

        def get_android_manifest_xml(self):
            return etree.fromstring("<manifest />")

    monkeypatch.setattr(scanner, "APK", ApkWithoutApp)
    path = make_zip(tmp_path / "theme.apk", {"AndroidManifest.xml": "x"})
    with pytest.raises(BadApkError, match="no app inside"):
        open_apk(path)


class FakeApk:
    """Stands in for a real APK, so we can test names without needing an app."""

    def __init__(self, name, version):
        self.name = name
        self.version = version

    def get_app_name(self):
        return self.name

    def get_package(self):
        return "com.example.shop"

    def get_androidversion_name(self):
        return self.version


def test_reads_the_app_info():
    assert get_app_info(FakeApk("Shop", "1.4.0")) == {
        "appName": "Shop",
        "packageName": "com.example.shop",
        "version": "1.4.0",
    }


def test_uses_the_package_when_the_name_is_missing():
    assert get_app_info(FakeApk("", "1.0"))["appName"] == "com.example.shop"
    assert get_app_info(FakeApk("@7F0B001C", "1.0"))["appName"] == "com.example.shop"


def test_says_unknown_when_the_version_is_missing():
    assert get_app_info(FakeApk("Shop", None))["version"] == "unknown"


@pytest.mark.parametrize("link", [None, "@7F150003", "not a link"])
def test_network_rules_are_none_when_missing_or_broken(link):
    class ApkWithoutResources:
        def get_android_manifest_xml(self):
            manifest = etree.fromstring("<manifest><application /></manifest>")
            if link:
                manifest.find("application").set(ANDROID + "networkSecurityConfig", link)
            return manifest

        def get_android_resources(self):
            return None

    assert get_network_rules(ApkWithoutResources()) is None
