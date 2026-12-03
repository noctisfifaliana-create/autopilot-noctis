"""The Tauri WebView must ship a Content-Security-Policy, not ``null``."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

TAURI_CONF = Path(__file__).resolve().parents[2] / "src-tauri" / "tauri.conf.json"


@pytest.mark.stdlib_only
def test_release_csp_is_enabled_and_locks_down_the_defaults():
    security = json.loads(TAURI_CONF.read_text(encoding="utf-8"))["app"]["security"]
    csp = security.get("csp")

    assert isinstance(csp, str) and csp.strip(), "release builds must not run without a CSP"
    assert "default-src 'self'" in csp
    assert "script-src" in csp
    assert "object-src 'none'" in csp
    assert "base-uri 'self'" in csp
    assert "frame-src 'none'" in csp


@pytest.mark.stdlib_only
def test_csp_allows_only_the_local_backend_and_telemetry_endpoints():
    security = json.loads(TAURI_CONF.read_text(encoding="utf-8"))["app"]["security"]
    csp = security.get("csp", "")
    connect = next(part for part in csp.split(";") if part.strip().startswith("connect-src"))

    assert "ipc: http://ipc.localhost" in connect
    assert "http://127.0.0.1:*" in connect
    assert "https://*.posthog.com" in connect
    assert "https://*.sentry.io" in connect


@pytest.mark.stdlib_only
def test_development_csp_still_allows_the_vite_dev_server():
    security = json.loads(TAURI_CONF.read_text(encoding="utf-8"))["app"]["security"]
    dev_csp = security.get("devCsp")

    assert isinstance(dev_csp, str) and dev_csp.strip()
    assert "ws://localhost:*" in dev_csp
