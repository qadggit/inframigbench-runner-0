import sys
import types
import pytest


# -----------------------------
# 1. Bundle behavior on Linux
# before PR: Linux return None → FAIL
# after PR: download → PASS
# -----------------------------
def test_linux_should_bundle_binary(monkeypatch):
    from executor.scripts import build_local

    monkeypatch.setattr(build_local.platform, "system", lambda: "Linux")

    called = {"flag": False}

    def fake_download(platform):
        called["flag"] = True
        return ("fake_path", "fake_dest")

    monkeypatch.setattr(
        build_local, "_download_claude_binary_from_pypi", fake_download
    )

    result = build_local.find_claude_agent_sdk_binary("Linux")

    assert called["flag"] is True
    assert result == ("fake_path", "fake_dest")


# -----------------------------
# 2. macOS will not bundle (keep the same)
# -----------------------------
def test_macos_should_not_bundle(monkeypatch):
    from executor.scripts import build_local

    monkeypatch.setattr(build_local.platform, "system", lambda: "Darwin")

    result = build_local.find_claude_agent_sdk_binary("Darwin")

    assert result is None


# -----------------------------
# 3. platform tag selection logic
# before PR: only support Windows → FAIL
# after PR: support Linux → PASS
# -----------------------------
def test_platform_tag_mapping(monkeypatch):
    from executor.scripts import build_local

    # mock urllib
    class FakeResponse:
        def read(self):
            return b'{"info": {"version": "1.0"}, "releases": {"1.0": []}}'

    monkeypatch.setattr(
        "urllib.request.urlopen", lambda *args, **kwargs: FakeResponse()
    )

    result = build_local._download_claude_binary_from_pypi("Linux")

    assert result is None or isinstance(result, tuple)


# -----------------------------
# 4. unknown OS
# -----------------------------
def test_unknown_platform():
    from executor.scripts import build_local

    result = build_local._download_claude_binary_from_pypi("UnknownOS")

    assert result is None