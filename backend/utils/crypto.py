"""
Encryption helpers for sensitive values such as stored cookies.

The Fernet key comes from ``ENCRYPTION_KEY`` when it is set. Otherwise it is
generated once and persisted in the application data directory. Generating a
fresh key on every call would silently make previously encrypted values
undecryptable after a restart, so the persisted key is the only supported
fallback.
"""

from __future__ import annotations

import base64
import logging
import os
from functools import lru_cache
from pathlib import Path

from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)

KEY_FILE_NAME = ".encryption_key"
_INVALID_KEY_MESSAGE = (
    "ENCRYPTION_KEY must be a url-safe base64-encoded 32-byte Fernet key "
    "(44 characters). Generate one with: "
    "python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
)


def _key_file_path() -> Path:
    # Imported lazily so this module stays importable before the app sets up
    # environment variables (tests and CLI entry points import it early).
    from ..core.path_utils import get_data_directory

    return get_data_directory() / KEY_FILE_NAME


def _validate_key(key: bytes) -> None:
    try:
        Fernet(key)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(_INVALID_KEY_MESSAGE) from exc


def _read_key_file(path: Path) -> bytes | None:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise RuntimeError(f"Cannot read the encryption key file {path}: {exc}") from exc
    key = raw.strip()
    if not key:
        raise RuntimeError(f"The encryption key file {path} is empty")
    _validate_key(key)
    return key


def _write_key_file(path: Path, key: bytes) -> None:
    """Create the key file atomically with owner-only permissions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        # Another process won the race; the caller re-reads the file.
        return
    try:
        os.write(fd, key)
        os.fsync(fd)
    finally:
        os.close(fd)


@lru_cache(maxsize=8)
def _load_or_create_key(path_str: str) -> bytes:
    path = Path(path_str)
    key = _read_key_file(path)
    if key is not None:
        return key

    generated = Fernet.generate_key()
    _write_key_file(path, generated)
    # O_EXCL means a concurrent writer may have created the file first; always
    # trust what is on disk so processes in the same data dir agree on one key.
    persisted = _read_key_file(path)
    if persisted is None:
        raise RuntimeError(f"Failed to persist the encryption key file {path}")
    return persisted


def get_encryption_key() -> bytes:
    """Return the Fernet key used to encrypt stored secrets.

    Resolution order: ``ENCRYPTION_KEY``, then ``<data dir>/.encryption_key``.
    The fallback file is generated on first use and reused afterwards.
    """
    env_key = os.getenv("ENCRYPTION_KEY")
    if env_key and env_key.strip():
        key = env_key.strip().encode("utf-8")
        _validate_key(key)
        return key

    path = _key_file_path()
    key = _load_or_create_key(str(path))
    logger.debug("Using the encryption key stored at %s", path)
    return key


def reset_encryption_key_cache() -> None:
    """Clear the in-process key cache. Tests call this after changing data dirs."""
    _load_or_create_key.cache_clear()


def encrypt_data(data: str) -> str:
    """Encrypt a string and return it base64-encoded for safe storage."""
    try:
        fernet = Fernet(get_encryption_key())
        return base64.b64encode(fernet.encrypt(data.encode("utf-8"))).decode("ascii")
    except Exception as exc:
        logger.error("Failed to encrypt data: %s", exc)
        raise


def decrypt_data(encrypted_data: str) -> str:
    """Decrypt a value produced by :func:`encrypt_data`."""
    try:
        fernet = Fernet(get_encryption_key())
        token = base64.b64decode(encrypted_data.encode("ascii"))
        return fernet.decrypt(token).decode("utf-8")
    except Exception as exc:
        logger.error("Failed to decrypt data: %s", exc)
        raise
