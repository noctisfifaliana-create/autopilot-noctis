"""Every user-facing HTTP error detail must exist as an i18n key.

FastAPI handlers raise ``HTTPException(detail="中文…")``. The frontend renders
that string through ``t(errorText(e))``, and the repo uses the Chinese sentence
itself as the locale key (the same convention as
``backend/core/failure_messages.json``). If a new Chinese detail string is not
present in ``en.json`` / ``fr.json``, English and French users see raw Chinese.

This guards the English-primary / full-French contract at the backend boundary.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND = REPO_ROOT / "backend"
LOCALES = REPO_ROOT / "frontend" / "src" / "i18n" / "locales"
CJK = re.compile(r"[\u4e00-\u9fff]")


def _user_facing_details() -> dict[str, str]:
    """Return {detail string: "path:line"} for constant CJK HTTPException copy."""
    found: dict[str, str] = {}
    for path in BACKEND.rglob("*.py"):
        if "__pycache__" in path.parts or "tests" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:  # A transient lock or a file removed mid-scan.
            continue
        try:
            tree = ast.parse(text, filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = getattr(func, "id", None) or getattr(func, "attr", None)
            if name != "HTTPException":
                continue
            for kw in node.keywords:
                if kw.arg not in ("detail", "message"):
                    continue
                value = kw.value
                if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
                    continue
                if CJK.search(value.value):
                    found.setdefault(value.value, f"{path.relative_to(REPO_ROOT)}:{node.lineno}")
    return found


def _user_facing_templates() -> dict[str, str]:
    """Return {template: "path:line"} for CJK f-string HTTPException copy.

    A detail such as ``f"获取失败: {exc}"`` becomes the catalog key
    ``"获取失败: {{error}}"``: the frontend translates the static prefix and keeps
    the runtime value verbatim. Only a single trailing value is supported, so a
    value in the middle (or several values) must be rewritten to ``前缀: {value}``.
    """
    found: dict[str, str] = {}
    malformed: list[str] = []
    for path in BACKEND.rglob("*.py"):
        if "__pycache__" in path.parts or "tests" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:  # A transient lock or a file removed mid-scan.
            continue
        try:
            tree = ast.parse(text, filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = getattr(func, "id", None) or getattr(func, "attr", None)
            if name != "HTTPException":
                continue
            for kw in node.keywords:
                if kw.arg not in ("detail", "message") or not isinstance(kw.value, ast.JoinedStr):
                    continue
                segment = ast.get_source_segment(text, kw.value) or ""
                if not CJK.search(segment):
                    continue
                template = "".join(
                    value.value if isinstance(value, ast.Constant) else "{{error}}"
                    for value in kw.value.values
                )
                location = f"{path.relative_to(REPO_ROOT)}:{node.lineno}"
                if not template.endswith("{{error}}"):
                    malformed.append(f"{location}: {template!r}")
                    continue
                found.setdefault(template, location)
    assert not malformed, (
        "interpolated HTTPException details must put the value last "
        "(f\"前缀: {value}\") so the static prefix is translatable:\n" + "\n".join(malformed)
    )
    return found


def _load_catalog(code: str) -> dict[str, str]:
    return json.loads((LOCALES / f"{code}.json").read_text(encoding="utf-8"))


@pytest.mark.stdlib_only
def test_every_chinese_http_detail_is_translated_for_english_and_french():
    details = _user_facing_details()
    assert details, "scan found no Chinese HTTPException details; the AST walk broke"

    en = _load_catalog("en")
    fr = _load_catalog("fr")

    def describe(missing: list[str]) -> str:
        return "\n".join(f"  {text!r} (from {details[text]})" for text in missing)

    missing_en = sorted(text for text in details if text not in en)
    missing_fr = sorted(text for text in details if text not in fr)
    assert not missing_en, f"{len(missing_en)} detail strings have no English key:\n{describe(missing_en)}"
    assert not missing_fr, f"{len(missing_fr)} detail strings have no French key:\n{describe(missing_fr)}"

    # Present-but-identity is the same leak to the reader; require a real translation.
    untranslated_en = sorted(text for text in details if not en[text].strip() or en[text] == text)
    untranslated_fr = sorted(text for text in details if not fr[text].strip() or fr[text] == text)
    assert not untranslated_en, f"{len(untranslated_en)} details are untranslated in English:\n{describe(untranslated_en)}"
    assert not untranslated_fr, f"{len(untranslated_fr)} details are untranslated in French:\n{describe(untranslated_fr)}"


@pytest.mark.stdlib_only
def test_every_interpolated_http_detail_prefix_is_translated():
    templates = _user_facing_templates()
    assert templates, "scan found no interpolated Chinese HTTPException details; the AST walk broke"

    en = _load_catalog("en")
    fr = _load_catalog("fr")

    def describe(missing: list[str]) -> str:
        return "\n".join(f"  {text!r} (from {templates[text]})" for text in missing)

    missing_en = sorted(text for text in templates if text not in en)
    missing_fr = sorted(text for text in templates if text not in fr)
    assert not missing_en, f"{len(missing_en)} detail prefixes have no English key:\n{describe(missing_en)}"
    assert not missing_fr, f"{len(missing_fr)} detail prefixes have no French key:\n{describe(missing_fr)}"

    untranslated_en = sorted(text for text in templates if not en[text].strip() or en[text] == text)
    untranslated_fr = sorted(text for text in templates if not fr[text].strip() or fr[text] == text)
    assert not untranslated_en, f"{len(untranslated_en)} prefixes are untranslated in English:\n{describe(untranslated_en)}"
    assert not untranslated_fr, f"{len(untranslated_fr)} prefixes are untranslated in French:\n{describe(untranslated_fr)}"

    # The frontend fills exactly this placeholder, so every translation needs it.
    missing_placeholder = sorted(text for text in templates if "{{error}}" not in en[text] or "{{error}}" not in fr[text])
    assert not missing_placeholder, f"{len(missing_placeholder)} prefixes lost the {{{{error}}}} placeholder:\n{describe(missing_placeholder)}"
