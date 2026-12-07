"""Investigation briefs and schemas stay consistent.

Full JSON Schema validation is not implemented (no runtime dependency);
these checks cover required keys, enums and patterns used by briefs.
"""

import json
from pathlib import Path
import re
import tomllib

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
BRIEFS = sorted(
    (ROOT / "investigations" / "available").glob("INV-*/investigation.toml")
)


@pytest.mark.parametrize("name", ["investigation", "submission", "review"])
def test_schemas_are_json(name):
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
    assert schema["$schema"].startswith("https://json-schema.org/")
    assert schema["required"]


def test_there_are_briefs():
    assert BRIEFS


@pytest.mark.parametrize("path", BRIEFS, ids=lambda p: p.parent.name)
def test_brief_matches_schema_basics(path):
    schema = json.loads(
        (SCHEMAS / "investigation.schema.json").read_text(encoding="utf-8")
    )
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    props = schema["properties"]
    assert set(schema["required"]) <= set(data)
    assert set(data) <= set(props)
    assert re.fullmatch(props["id"]["pattern"], data["id"])
    assert data["id"] == path.parent.name
    assert data["kind"] in props["kind"]["enum"]
    assert data["status"] in props["status"]["enum"]
    assert data["review"]["method"] in props["review"]["properties"]["method"]["enum"]
    assert (path.parent / data["brief"]).is_file()
    for item in data["inputs"]:
        assert re.fullmatch("[0-9a-f]{64}", item["sha256"])


def test_brief_inputs_match_acquisition_manifest():
    manifests = ROOT / "corpus" / "manifests"
    for path in BRIEFS:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        for item in data["inputs"]:
            manifest = (
                manifests / item["corpus_id"] / f"{item['version_id']}.acquisition.toml"
            )
            recorded = tomllib.loads(manifest.read_text(encoding="utf-8"))
            hashes = {f["path"]: f["sha256"] for f in recorded["file"]}
            assert hashes[item["file"]] == item["sha256"]
