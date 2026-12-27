import pytest

from scanner.secrets import check_secrets


class FakeApk:
    def __init__(self, files):
        self.files = files

    def get_files(self):
        return list(self.files)

    def get_file(self, name):
        if self.files[name] is None:
            raise ValueError("broken file")
        return self.files[name]


def find_ids(content, name="classes.dex"):
    return [finding["id"] for finding in check_secrets(FakeApk({name: content}))]


# The keys are put together here, so that no secret scanner mistakes this file for a real leak.
FAKE_SECRETS = [
    b"AKIA" + b"A1B2C3D4E5F6G7H8",
    b"sk_live_" + b"a1B2" * 6,
    b"ghp_" + b"a1B2" * 9,
    b"xoxb-" + b"123456789012-" + b"a1B2" * 5,
    b"-----BEGIN RSA " + b"PRIVATE KEY-----\\n" + b"MIIE" * 12,
    b"https://admin:" + b"hunter22@api.example.com/v1",
]


@pytest.mark.parametrize("secret", FAKE_SECRETS)
def test_finds_a_secret_and_never_shows_all_of_it(secret):
    [finding] = check_secrets(FakeApk({"classes.dex": b"\x00text\x20" + secret + b"\x00more"}))
    assert finding["id"] == "secrets-in-app"
    assert finding["affectedPart"] == "classes.dex"
    assert secret.decode() not in finding["proof"]
    assert "hunter22" not in finding["proof"]


@pytest.mark.parametrize(
    "text",
    [
        b"",
        b"just some text",
        b"-----BEGIN PRIVATE KEY-----\x00-----END PRIVATE KEY-----",
        b"https://example.com:8080/user@example.com",
        b"sk_test_" + b"a1B2" * 6,
    ],
)
def test_ordinary_text_is_fine(text):
    assert find_ids(text) == []


def test_a_google_key_is_a_smaller_problem():
    assert find_ids(b"AIza" + b"a1B2c" * 7) == ["google-api-key"]


def test_finds_text_with_empty_bytes_between_letters():
    text = FAKE_SECRETS[0].decode().encode("utf-16-le")
    assert find_ids(text, name="resources.arsc") == ["secrets-in-app"]


def test_a_broken_file_does_not_stop_the_scan():
    apk = FakeApk({"broken.txt": None, "good.txt": FAKE_SECRETS[0]})
    assert len(check_secrets(apk)) == 1
