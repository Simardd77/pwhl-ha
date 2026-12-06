"""Checks that files which must stay in step with each other do. Run: python -m pytest tests"""

import json
import re
from pathlib import Path

PKG = Path(__file__).parent.parent / "custom_components" / "pwhl"


def test_version_is_the_same_in_manifest_and_const():
    manifest = json.loads((PKG / "manifest.json").read_text(encoding="utf-8"))[
        "version"
    ]
    const = re.search(
        r'^VERSION = "([^"]+)"', (PKG / "const.py").read_text(encoding="utf-8"), re.M
    ).group(1)
    assert manifest == const, "bump the version in manifest.json and const.py together"


def test_strings_json_matches_english_translation():
    strings = json.loads((PKG / "strings.json").read_text(encoding="utf-8"))
    english = json.loads((PKG / "translations" / "en.json").read_text(encoding="utf-8"))
    assert strings == english


def _keys(node, prefix=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _keys(v, f"{prefix}.{k}")
    else:
        yield prefix


def test_english_and_french_translations_have_the_same_keys():
    en = json.loads((PKG / "translations" / "en.json").read_text(encoding="utf-8"))
    fr = json.loads((PKG / "translations" / "fr.json").read_text(encoding="utf-8"))
    assert set(_keys(en)) == set(_keys(fr))


def test_card_labels_exist_in_both_languages():
    src = (PKG / "www" / "lib" / "base.js").read_text(encoding="utf-8")
    block = src[src.index("const STRINGS = {") : src.index("// Penalty names")]

    def section(name, nxt):
        start = block.index(f"  {name}: {{")
        end = block.index(f"  {nxt}: {{") if nxt else len(block)
        return set(re.findall(r'(\w+): "', block[start:end]))

    assert section("en", "fr") == section("fr", None)
