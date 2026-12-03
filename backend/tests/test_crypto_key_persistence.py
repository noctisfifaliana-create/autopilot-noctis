"""Regression tests for the persistent Fernet key used by stored secrets.

The pre-fix ``get_encryption_key`` generated a new key on every call, so
encrypting and decrypting the same value already failed inside one process and
every stored cookie became unreadable after a restart.
"""

from __future__ import annotations

import os

import pytest
from cryptography.fernet import Fernet

from backend.utils import crypto


@pytest.mark.stdlib_only
def test_encryption_key_survives_a_restart(tmp_path, monkeypatch):
    monkeypatch.delenv("ENCRYPTION_KEY", raising=False)
    monkeypatch.setenv("AUTOCLIP_DATA_DIR", str(tmp_path))
    crypto.reset_encryption_key_cache()

    token = crypto.encrypt_data("SESSDATA=secret-cookie-value")
    key_file = tmp_path / crypto.KEY_FILE_NAME
    assert key_file.exists(), "the fallback key must be persisted for the next process"
    stored_key = key_file.read_bytes()

    # A new process starts with an empty in-memory cache.
    crypto.reset_encryption_key_cache()
    assert crypto.decrypt_data(token) == "SESSDATA=secret-cookie-value"
    assert key_file.read_bytes() == stored_key


@pytest.mark.stdlib_only
def test_generated_key_file_is_valid_and_owner_only(tmp_path, monkeypatch):
    monkeypatch.delenv("ENCRYPTION_KEY", raising=False)
    monkeypatch.setenv("AUTOCLIP_DATA_DIR", str(tmp_path))
    crypto.reset_encryption_key_cache()

    key_file = tmp_path / crypto.KEY_FILE_NAME
    crypto.encrypt_data("value")
    Fernet(key_file.read_bytes())  # raises if the file is not a valid Fernet key

    if os.name == "posix":
        assert key_file.stat().st_mode & 0o777 == 0o600


@pytest.mark.stdlib_only
def test_environment_key_takes_precedence(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTOCLIP_DATA_DIR", str(tmp_path))
    generated = Fernet.generate_key()
    monkeypatch.setenv("ENCRYPTION_KEY", generated.decode("ascii"))
    crypto.reset_encryption_key_cache()

    assert crypto.get_encryption_key() == generated
    assert not (tmp_path / crypto.KEY_FILE_NAME).exists()
    assert crypto.decrypt_data(crypto.encrypt_data("value")) == "value"


@pytest.mark.stdlib_only
def test_invalid_environment_key_fails_with_actionable_message(monkeypatch):
    monkeypatch.setenv("ENCRYPTION_KEY", "not-a-fernet-key")
    with pytest.raises(RuntimeError, match="url-safe base64"):
        crypto.get_encryption_key()
