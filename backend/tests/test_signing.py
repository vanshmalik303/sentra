from types import SimpleNamespace

import pytest

from scanner.signing import check_signing


class FakeApk:
    def __init__(self, versions, name="My Company"):
        self.versions = versions
        self.name = name

    def is_signed_v1(self):
        return "1" in self.versions

    def is_signed_v2(self):
        return "2" in self.versions

    def is_signed_v3(self):
        return "3" in self.versions

    def is_signed_v31(self):
        return "3.1" in self.versions

    def get_certificates(self):
        if self.name is None:
            raise ValueError("broken certificate")
        return [SimpleNamespace(subject=SimpleNamespace(native={"common_name": self.name}))]


@pytest.mark.parametrize(
    "apk, expected",
    [
        (FakeApk([]), ["not-signed"]),
        (FakeApk(["1"]), ["old-signature"]),
        (FakeApk(["1", "2"]), []),
        (FakeApk(["3"]), []),
        (FakeApk(["2"], name="Android Debug"), ["debug-key"]),
        (FakeApk(["1"], name="Android Debug"), ["debug-key", "old-signature"]),
        (FakeApk(["2"], name=None), []),
    ],
)
def test_signing(apk, expected):
    assert [finding["id"] for finding in check_signing(apk)] == expected
