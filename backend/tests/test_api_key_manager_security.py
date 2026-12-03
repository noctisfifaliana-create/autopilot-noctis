"""Regression tests for APIKeyManager lifecycle and store safety.

Pre-fix behaviour:
* importing the module constructed the manager, which raised
  ``ConfigurationError`` when ``AUTO_CLIPS_MASTER_PASSWORD`` was unset;
* every install derived its key from the same fixed salt;
* an unreadable ``keys.enc`` was treated as an empty store, so the next save
  overwrote (destroyed) the user's keys.
"""

from __future__ import annotations

import importlib
import os

import pytest

from backend.utils import api_key_manager as module
from backend.utils.api_key_manager import APIKeyManager
from backend.utils.error_handler import ConfigurationError

VALID_KEY = "sk-" + "a" * 32


@pytest.mark.stdlib_only
def test_module_import_does_not_require_a_master_password(monkeypatch, tmp_path):
    monkeypatch.delenv("AUTO_CLIPS_MASTER_PASSWORD", raising=False)
    monkeypatch.delenv("AUTO_CLIPS_DEV_MODE", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    importlib.reload(module)  # must not construct a manager or touch the home dir


@pytest.mark.stdlib_only
def test_machine_secret_keeps_keys_readable_across_restarts(tmp_path, monkeypatch):
    monkeypatch.delenv("AUTO_CLIPS_MASTER_PASSWORD", raising=False)
    monkeypatch.delenv("AUTO_CLIPS_DEV_MODE", raising=False)
    storage = tmp_path / "api_keys"

    first = APIKeyManager(storage_path=storage)
    assert (storage / ".master_key").exists()
    assert first.add_api_key("dashscope-main", VALID_KEY)

    # A new process reads the persisted machine secret instead of raising.
    second = APIKeyManager(storage_path=storage)
    assert second.get_api_key("dashscope-main") == VALID_KEY


@pytest.mark.stdlib_only
def test_new_stores_do_not_share_a_fixed_salt(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTO_CLIPS_MASTER_PASSWORD", "test-password")
    APIKeyManager(storage_path=tmp_path / "one")
    APIKeyManager(storage_path=tmp_path / "two")

    assert (tmp_path / "one" / "kdf_salt").read_bytes() != (tmp_path / "two" / "kdf_salt").read_bytes()


@pytest.mark.stdlib_only
def test_existing_store_without_a_salt_file_stays_readable(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTO_CLIPS_MASTER_PASSWORD", "test-password")
    storage = tmp_path / "api_keys"
    storage.mkdir()
    legacy_fernet = APIKeyManager._create_fernet("test-password", b"auto_clips_salt")
    payload = (
        '{"legacy": {"api_key": "' + VALID_KEY + '", "provider": "dashscope", '
        '"is_active": true, "usage_count": 0}}'
    ).encode("utf-8")
    (storage / "keys.enc").write_bytes(legacy_fernet.encrypt(payload))

    manager = APIKeyManager(storage_path=storage)
    assert manager.get_api_key("legacy") == VALID_KEY
    assert (storage / "kdf_salt").read_bytes() == b"auto_clips_salt"


@pytest.mark.stdlib_only
def test_unreadable_store_is_never_overwritten(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTO_CLIPS_MASTER_PASSWORD", "test-password")
    storage = tmp_path / "api_keys"
    storage.mkdir()
    corrupt = b"not-a-fernet-token"
    (storage / "keys.enc").write_bytes(corrupt)

    manager = APIKeyManager(storage_path=storage)
    with pytest.raises(ConfigurationError, match="not overwritten"):
        manager.add_api_key("dashscope-main", VALID_KEY)

    assert (storage / "keys.enc").read_bytes() == corrupt


@pytest.mark.stdlib_only
def test_encrypted_store_is_owner_only(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTO_CLIPS_MASTER_PASSWORD", "test-password")
    storage = tmp_path / "api_keys"
    manager = APIKeyManager(storage_path=storage)
    manager.add_api_key("dashscope-main", VALID_KEY)

    if os.name == "posix":
        assert (storage / "keys.enc").stat().st_mode & 0o777 == 0o600


@pytest.mark.stdlib_only
def test_machine_secret_and_salt_are_reused_across_processes(tmp_path, monkeypatch):
    monkeypatch.delenv("AUTO_CLIPS_MASTER_PASSWORD", raising=False)
    monkeypatch.delenv("AUTO_CLIPS_DEV_MODE", raising=False)
    storage = tmp_path / "api_keys"

    APIKeyManager(storage_path=storage)
    machine_secret = (storage / ".master_key").read_bytes()
    salt = (storage / "kdf_salt").read_bytes()

    # A second "process" must trust the persisted values, not replace them.
    APIKeyManager(storage_path=storage)
    assert (storage / ".master_key").read_bytes() == machine_secret
    assert (storage / "kdf_salt").read_bytes() == salt


@pytest.mark.stdlib_only
def test_exclusive_secret_creation_never_clobbers_an_existing_file(tmp_path):
    target = tmp_path / ".master_key"
    assert APIKeyManager._create_secret_exclusive(target, b"first")
    assert APIKeyManager._create_secret_exclusive(target, b"second") is False
    assert target.read_bytes() == b"first"
