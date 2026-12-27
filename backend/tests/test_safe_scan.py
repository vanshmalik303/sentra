import zipfile

import pytest

from scanner import safe_scan
from scanner.open_apk import BadApkError
from scanner.safe_scan import scan_safely


def test_passes_on_the_reason_from_the_other_process(tmp_path):
    path = tmp_path / "photo.apk"
    path.write_text("I am not an APK")
    with pytest.raises(BadApkError, match="not an APK"):
        scan_safely(str(path))


def test_stops_a_scan_that_takes_too_long(tmp_path, monkeypatch):
    monkeypatch.setattr(safe_scan, "MAX_SECONDS", 0.01)
    with pytest.raises(BadApkError, match="too long"):
        scan_safely(str(tmp_path / "any.apk"))


def test_stops_a_scan_that_uses_too_much_memory(tmp_path, monkeypatch):
    path = tmp_path / "big.apk"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("AndroidManifest.xml", b"0" * 200 * safe_scan.ONE_MB)
    monkeypatch.setattr(safe_scan, "MAX_MEMORY", 150 * safe_scan.ONE_MB)
    with pytest.raises(BadApkError, match="too much memory"):
        scan_safely(str(path))


def test_a_crash_does_not_reach_the_user(tmp_path, monkeypatch):
    monkeypatch.setattr(safe_scan, "MAX_MEMORY", "not a number")  # Crashes the other process.
    with pytest.raises(BadApkError, match="stopped the scan"):
        scan_safely(str(tmp_path / "missing.apk"))
