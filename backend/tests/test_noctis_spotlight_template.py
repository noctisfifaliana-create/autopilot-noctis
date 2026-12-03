"""Validation and localization tests for the Noctis Spotlight Studio template."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_DIR = REPO_ROOT / "backend" / "assets" / "templates" / "noctis_spotlight"


@pytest.mark.stdlib_only
def test_noctis_spotlight_template_contract_and_locales():
    yaml = pytest.importorskip("yaml")

    assert TEMPLATE_DIR.is_dir()
    for filename in ("template.yaml", "index.html", "style.css", "template.js"):
        assert (TEMPLATE_DIR / filename).is_file(), f"missing {filename}"

    spec = yaml.safe_load((TEMPLATE_DIR / "template.yaml").read_text(encoding="utf-8"))
    assert spec["id"] == "noctis_spotlight"
    assert spec["name"]["en"] == "Noctis Spotlight"
    assert spec["name"]["locales"]["fr"] == "Projecteur Noctis"
    assert spec["name"]["zh"] == "夜光焦点"
    assert spec["meta"]["desc"]["en"]
    assert spec["meta"]["desc"]["locales"]["fr"]

    var_by_key = {v["key"]: v for v in spec["variables"]}
    assert var_by_key["accent_color"]["label"]["en"] == "Accent"
    assert var_by_key["accent_color"]["label"]["locales"]["fr"] == "Accentuation"
    assert var_by_key["font_scale"]["label"]["en"] == "Size"
    assert var_by_key["font_scale"]["label"]["locales"]["fr"] == "Taille"

    html = (TEMPLATE_DIR / "index.html").read_text(encoding="utf-8")
    css = (TEMPLATE_DIR / "style.css").read_text(encoding="utf-8")
    js = (TEMPLATE_DIR / "template.js").read_text(encoding="utf-8")
    assert "template.js" in html and "style.css" in html
    for hook in ("window.setData", "window.renderFrame", "window.occupiedRects"):
        assert hook in js
    for forbidden in ("Date.now", "performance.now", "fetch(", "XMLHttpRequest", "WebSocket"):
        assert forbidden not in js
    assert "@keyframes" not in css and "animation:" not in css
    for text in (html, css, js):
        cleaned = re.sub(r"https?://www\.w3\.org/(2000/svg|1999/xlink)\b", "", text)
        assert not re.search(r"https?://", cleaned)


@pytest.mark.stdlib_only
def test_noctis_spotlight_loads_in_shipping_registry():
    pytest.importorskip("sqlalchemy")
    pytest.importorskip("pydantic")
    from backend.services.studio.templates.registry import load_shipping

    shipping = load_shipping()
    assert "noctis_spotlight" in shipping
