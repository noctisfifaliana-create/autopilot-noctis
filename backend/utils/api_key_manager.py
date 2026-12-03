"""
API key manager: encrypted local storage, validation and rotation.

The store is encrypted with a key derived from a master password. The master
password comes from ``AUTO_CLIPS_MASTER_PASSWORD`` when set; the development
password is used only when ``AUTO_CLIPS_DEV_MODE`` is set. Otherwise a random
machine-local secret is created next to the store, so the desktop app works
without asking the user to manage one more password while still keeping the
keys unreadable to a copied ``keys.enc`` file.

The manager is created lazily: importing this module must never fail because
the environment is not configured yet.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .error_handler import ConfigurationError, ValidationError

logger = logging.getLogger(__name__)

# Salt used by releases before the salt was randomized. Kept only so existing
# stores remain readable; new stores always get a random per-install salt.
_LEGACY_SALT = b"auto_clips_salt"
_SALT_FILE = "kdf_salt"
_MACHINE_KEY_FILE = ".master_key"
_KDF_ITERATIONS = 100_000


class APIKeyManager:
    """Manage API keys stored encrypted on disk."""

    def __init__(self, storage_path: Optional[Path] = None, master_password: Optional[str] = None):
        """
        Args:
            storage_path: Directory holding the encrypted store.
            master_password: Password used to derive the encryption key.
        """
        self.storage_path = storage_path or Path.home() / ".auto_clips" / "api_keys"
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.keys_file = self.storage_path / "keys.enc"
        self.metadata_file = self.storage_path / "metadata.json"

        self.master_password = master_password or self._get_master_password()
        self.fernet = self._create_fernet(self.master_password, self._load_or_create_salt())
        self._load_error: Optional[str] = None

        self._load_keys()

    def _get_master_password(self) -> str:
        """Resolve the master password, never failing on a fresh install."""
        master_password = os.getenv("AUTO_CLIPS_MASTER_PASSWORD")
        if master_password:
            return master_password

        if os.getenv("AUTO_CLIPS_DEV_MODE"):
            return "dev_master_password"

        # Desktop installs cannot ask the user for an extra password on every
        # launch. A random secret stored beside the (already owner-only) key
        # store keeps the encrypted blob useless if it is copied elsewhere.
        machine_key_file = self.storage_path / _MACHINE_KEY_FILE
        try:
            secret = machine_key_file.read_text(encoding="ascii").strip()
        except FileNotFoundError:
            secret = ""
        except OSError as exc:
            raise ConfigurationError(f"Cannot read the local API key secret: {exc}") from exc

        if not secret:
            generated = base64.urlsafe_b64encode(os.urandom(32)).decode("ascii")
            # Create with O_EXCL so the API process and the worker cannot each
            # derive a different key from their own secret. Whoever wins the
            # race, everyone re-reads the persisted value.
            self._create_secret_exclusive(machine_key_file, generated.encode("ascii"))
            try:
                secret = machine_key_file.read_text(encoding="ascii").strip()
            except OSError as exc:
                raise ConfigurationError(f"Cannot read the local API key secret: {exc}") from exc
            if not secret:
                raise ConfigurationError("The local API key secret file is empty")
            logger.warning(
                "AUTO_CLIPS_MASTER_PASSWORD is not set; using the machine-local secret at %s",
                machine_key_file,
            )
        return secret

    def _load_or_create_salt(self) -> bytes:
        """Return the KDF salt, creating one and preserving legacy stores."""
        salt_file = self.storage_path / _SALT_FILE
        try:
            salt = salt_file.read_bytes()
        except FileNotFoundError:
            salt = b""
        except OSError as exc:
            raise ConfigurationError(f"Cannot read the API key salt: {exc}") from exc

        if len(salt) >= 16:
            return salt

        if self.keys_file.exists():
            # Existing store: keep decryptable with the historical salt rather
            # than re-encrypting during the upgrade.
            self._write_secret(salt_file, _LEGACY_SALT)
            logger.warning("Existing API key store uses the legacy fixed salt; new installs use a random one")
            return _LEGACY_SALT

        salt = os.urandom(32)
        if not self._create_secret_exclusive(salt_file, salt):
            # Another process created the salt between the read and here.
            try:
                salt = salt_file.read_bytes()
            except OSError as exc:
                raise ConfigurationError(f"Cannot read the API key salt: {exc}") from exc
            if len(salt) < 16:
                raise ConfigurationError("The API key salt file is invalid")
        return salt

    @staticmethod
    def _create_fernet(master_password: str, salt: bytes) -> Fernet:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=_KDF_ITERATIONS,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))
        return Fernet(key)

    def _load_keys(self) -> None:
        """Load stored keys, remembering failures so saves cannot erase them."""
        self.keys: Dict[str, Dict[str, Any]] = {}

        if self.keys_file.exists():
            try:
                encrypted_data = self.keys_file.read_bytes()
                decrypted_data = self.fernet.decrypt(encrypted_data)
                self.keys = json.loads(decrypted_data.decode("utf-8"))
                logger.info("Loaded %d API keys", len(self.keys))
            except Exception as exc:  # noqa: BLE001 - any failure leaves the store unreadable
                # InvalidToken has an empty str(); the flag must still be truthy.
                self._load_error = str(exc) or exc.__class__.__name__
                logger.error(
                    "Could not decrypt the API key store at %s; refusing to overwrite it (%s)",
                    self.keys_file,
                    exc,
                )

        self.metadata: Dict[str, Any] = {}
        if self.metadata_file.exists():
            try:
                self.metadata = json.loads(self.metadata_file.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                logger.warning("Could not load API key metadata: %s", exc)
                self.metadata = {}

    def _save_keys(self) -> None:
        """Encrypt and atomically save the store."""
        if self._load_error:
            raise ConfigurationError(
                "The API key store could not be decrypted, so it was not overwritten. "
                "Restore the original AUTO_CLIPS_MASTER_PASSWORD or remove the unreadable store."
            )
        try:
            key_payload = json.dumps(self.keys, ensure_ascii=False).encode("utf-8")
            self._write_secret(self.keys_file, self.fernet.encrypt(key_payload))
            metadata_payload = json.dumps(self.metadata, ensure_ascii=False, indent=2).encode("utf-8")
            self._write_secret(self.metadata_file, metadata_payload)
            logger.debug("API keys saved")
        except OSError as exc:
            logger.error("Failed to save API keys: %s", exc)
            raise ConfigurationError(f"Failed to save API keys: {exc}") from exc

    @staticmethod
    def _create_secret_exclusive(path: Path, payload: bytes) -> bool:
        """Create ``path`` atomically, returning False when it already exists."""
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            return False
        try:
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        return True

    @staticmethod
    def _write_secret(path: Path, payload: bytes) -> None:
        """Write a file atomically with owner-only permissions."""
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)

    def add_api_key(self, key_name: str, api_key: str, provider: str = "dashscope",
                    description: str = "", expires_at: Optional[datetime] = None) -> bool:
        """Add an API key. Returns True on success."""
        try:
            if not self._validate_api_key_format(api_key, provider):
                raise ValidationError(f"Invalid {provider} API key format")
            if key_name in self.keys:
                logger.warning("API key name '%s' already exists and will be replaced", key_name)

            self.keys[key_name] = {
                "api_key": api_key,
                "provider": provider,
                "description": description,
                "created_at": datetime.now().isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else None,
                "last_used": None,
                "usage_count": 0,
                "is_active": True,
            }
            self.metadata["last_updated"] = datetime.now().isoformat()
            self.metadata["total_keys"] = len(self.keys)
            self._save_keys()
            logger.info("Added API key: %s", key_name)
            return True
        except Exception as exc:
            logger.error("Failed to add API key: %s", exc)
            raise

    def get_api_key(self, key_name: str) -> Optional[str]:
        """Return a key value, or None when missing, inactive or expired."""
        if key_name not in self.keys:
            return None

        key_info = self.keys[key_name]
        if not key_info.get("is_active", True):
            logger.warning("API key '%s' is inactive", key_name)
            return None

        if key_info.get("expires_at"):
            expires_at = datetime.fromisoformat(key_info["expires_at"])
            if datetime.now() > expires_at:
                logger.warning("API key '%s' has expired", key_name)
                return None

        key_info["last_used"] = datetime.now().isoformat()
        key_info["usage_count"] = key_info.get("usage_count", 0) + 1
        self._save_keys()
        return key_info["api_key"]

    def get_active_api_key(self, provider: str = "dashscope") -> Optional[str]:
        """Return the most recently used active key for a provider."""
        active_keys = []
        for key_name, key_info in self.keys.items():
            if key_info.get("provider") != provider or not key_info.get("is_active", True):
                continue
            if key_info.get("expires_at"):
                expires_at = datetime.fromisoformat(key_info["expires_at"])
                if datetime.now() > expires_at:
                    continue
            active_keys.append((key_name, key_info))

        if not active_keys:
            return None

        active_keys.sort(key=lambda item: item[1].get("last_used", ""), reverse=True)
        return active_keys[0][1]["api_key"]

    def remove_api_key(self, key_name: str) -> bool:
        """Remove a key. Returns False when it does not exist."""
        if key_name not in self.keys:
            logger.warning("API key '%s' does not exist", key_name)
            return False

        del self.keys[key_name]
        self.metadata["last_updated"] = datetime.now().isoformat()
        self.metadata["total_keys"] = len(self.keys)
        self._save_keys()
        logger.info("Removed API key: %s", key_name)
        return True

    def update_api_key(self, key_name: str, **updates) -> bool:
        """Update non-secret metadata for a key."""
        if key_name not in self.keys:
            logger.warning("API key '%s' does not exist", key_name)
            return False

        allowed_fields = ["description", "expires_at", "is_active"]
        for field, value in updates.items():
            if field in allowed_fields:
                if field == "expires_at" and value is not None and isinstance(value, datetime):
                    value = value.isoformat()
                self.keys[key_name][field] = value

        self.metadata["last_updated"] = datetime.now().isoformat()
        self._save_keys()
        logger.info("Updated API key: %s", key_name)
        return True

    def list_api_keys(self) -> List[Dict[str, Any]]:
        """List key metadata without exposing key values."""
        result = []
        for key_name, key_info in self.keys.items():
            safe_info = {
                "name": key_name,
                "provider": key_info.get("provider"),
                "description": key_info.get("description"),
                "created_at": key_info.get("created_at"),
                "expires_at": key_info.get("expires_at"),
                "last_used": key_info.get("last_used"),
                "usage_count": key_info.get("usage_count", 0),
                "is_active": key_info.get("is_active", True),
            }
            if key_info.get("expires_at"):
                expires_at = datetime.fromisoformat(key_info["expires_at"])
                safe_info["is_expired"] = datetime.now() > expires_at
            else:
                safe_info["is_expired"] = False
            result.append(safe_info)
        return result

    def test_api_key(self, key_name: str) -> Dict[str, Any]:
        """Run a local format check for a stored key."""
        api_key = self.get_api_key(key_name)
        if not api_key:
            return {"success": False, "error": "Key does not exist or has expired"}

        try:
            provider = self.keys.get(key_name, {}).get("provider", "dashscope")
            if self._validate_api_key_format(api_key, provider):
                return {"success": True, "message": "API key format is valid"}
            return {"success": False, "error": "API key format is invalid"}
        except Exception as exc:  # noqa: BLE001 - report, do not raise
            return {"success": False, "error": f"Test failed: {exc}"}

    def _validate_api_key_format(self, api_key: str, provider: str) -> bool:
        """Check basic per-provider key shape before storing it."""
        if not api_key or len(api_key.strip()) < 10:
            return False
        if provider == "dashscope":
            return api_key.startswith("sk-") and len(api_key) >= 20
        return True

    def rotate_api_key(self, key_name: str, new_api_key: str) -> bool:
        """Replace a stored key value and reset its usage counters."""
        if key_name not in self.keys:
            logger.warning("API key '%s' does not exist", key_name)
            return False

        old_key_info = self.keys[key_name]
        if not self._validate_api_key_format(new_api_key, old_key_info.get("provider", "dashscope")):
            raise ValidationError("The new API key format is invalid")

        self.keys[key_name]["api_key"] = new_api_key
        self.keys[key_name]["rotated_at"] = datetime.now().isoformat()
        self.keys[key_name]["last_used"] = None
        self.keys[key_name]["usage_count"] = 0
        self.metadata["last_updated"] = datetime.now().isoformat()
        self._save_keys()
        logger.info("Rotated API key: %s", key_name)
        return True

    def get_usage_statistics(self) -> Dict[str, Any]:
        """Return aggregate key usage statistics."""
        total_keys = len(self.keys)
        active_keys = sum(1 for key in self.keys.values() if key.get("is_active", True))
        expired_keys = 0
        total_usage = 0

        for key_info in self.keys.values():
            if key_info.get("expires_at"):
                expires_at = datetime.fromisoformat(key_info["expires_at"])
                if datetime.now() > expires_at:
                    expired_keys += 1
            total_usage += key_info.get("usage_count", 0)

        return {
            "total_keys": total_keys,
            "active_keys": active_keys,
            "expired_keys": expired_keys,
            "total_usage": total_usage,
            "last_updated": self.metadata.get("last_updated"),
        }

    def cleanup_expired_keys(self) -> int:
        """Remove expired keys and return how many were removed."""
        cleaned_count = 0
        current_time = datetime.now()
        keys_to_remove = []

        for key_name, key_info in self.keys.items():
            if key_info.get("expires_at"):
                expires_at = datetime.fromisoformat(key_info["expires_at"])
                if current_time > expires_at:
                    keys_to_remove.append(key_name)

        for key_name in keys_to_remove:
            self.remove_api_key(key_name)
            cleaned_count += 1

        if cleaned_count > 0:
            logger.info("Removed %d expired API keys", cleaned_count)
        return cleaned_count


_api_key_manager: Optional[APIKeyManager] = None


def get_api_key_manager() -> APIKeyManager:
    """Return the process-wide manager, creating it on first use."""
    global _api_key_manager
    if _api_key_manager is None:
        _api_key_manager = APIKeyManager()
    return _api_key_manager


def __getattr__(name: str) -> Any:
    # Preserve the historical ``api_key_manager`` module attribute without
    # constructing it (and possibly failing) at import time.
    if name == "api_key_manager":
        return get_api_key_manager()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def get_api_key(key_name: Optional[str] = None, provider: str = "dashscope") -> Optional[str]:
    """Return a named key, or the most recent active key for a provider."""
    manager = get_api_key_manager()
    if key_name:
        return manager.get_api_key(key_name)
    return manager.get_active_api_key(provider)


def set_api_key(api_key: str, key_name: str = "default", provider: str = "dashscope") -> bool:
    """Store an API key through the shared manager."""
    return get_api_key_manager().add_api_key(key_name, api_key, provider)
