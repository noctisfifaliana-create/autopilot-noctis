"""Tests for platform-native desktop data directory resolution."""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.core import path_utils


@pytest.mark.stdlib_only
def test_get_default_app_dir_uses_platform_locations(monkeypatch):
    monkeypatch.setattr(path_utils.platform, "system", lambda: "Windows")
    monkeypatch.setenv("APPDATA", r"C:\Users\Alice\AppData\Roaming")
    assert path_utils.get_default_app_dir() == Path(r"C:\Users\Alice\AppData\Roaming") / "AutoClip"

    monkeypatch.setattr(path_utils.platform, "system", lambda: "Darwin")
    assert path_utils.get_default_app_dir() == Path.home() / "Library" / "Application Support" / "AutoClip"

    monkeypatch.setattr(path_utils.platform, "system", lambda: "Linux")
    monkeypatch.setenv("XDG_DATA_HOME", "/tmp/xdg-data")
    assert path_utils.get_default_app_dir() == Path("/tmp/xdg-data") / "AutoClip"
