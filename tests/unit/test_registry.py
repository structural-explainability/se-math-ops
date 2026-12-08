from pathlib import Path
import tomllib

import pytest

from se_math_ops.acquisition.registry import (
    RegistryError,
    load_registry,
    parse_registry,
)

ROOT = Path(__file__).resolve().parents[2]


def minimal(**overrides):
    corpus = {
        "id": "c",
        "title": "C",
        "status": "implemented",
        "representation": "r",
        "upstream": "https://example.org",
        "license": "CC0-1.0",
        "license_evidence": "e",
        "redistribution": "permitted",
        "version": [
            {
                "id": "v1",
                "revision": "abc",
                "file": [
                    {
                        "path": "a.mm",
                        "url": "https://example.org/a.mm",
                        "role": "source",
                        "bytes": 3,
                    }
                ],
            }
        ],
    }
    corpus.update(overrides)
    return {"registry_version": "0", "corpus": [corpus]}


def test_repository_registry_loads():
    registry = load_registry(ROOT / "configs" / "corpora.toml")
    mm = registry.get("metamath-set-mm")
    assert mm.status == "implemented"
    assert mm.license == "CC0-1.0"
    version = mm.version()
    assert version.revision == "22572c1dcbf0cdafb706813109f3791d853c9309"
    assert {f.role for f in version.files} == {"source", "license", "documentation"}
    assert all(
        f.url.startswith("https://") and version.revision in f.url
        for f in version.files
    )
    planned = [c for c in registry.corpora if c.status == "planned"]
    assert {c.id for c in planned} >= {"naturalproofs"}
    assert all(not c.versions for c in planned)
    mathlib = registry.get("mathlib")
    version = mathlib.version()
    assert mathlib.status == "implemented"
    assert version.archive is not None and version.pins is not None
    assert version.revision in version.archive.url
    assert not version.files


def test_version_lookup():
    registry = parse_registry(minimal())
    corpus = registry.get("c")
    assert corpus.version("v1").total_bytes == 3
    with pytest.raises(RegistryError, match="Unknown version"):
        corpus.version("v2")
    with pytest.raises(RegistryError, match="Unknown corpus"):
        registry.get("nope")


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"status": "maybe"}, "unknown status"),
        ({"version": []}, "must declare a version"),
        ({"status": "planned"}, "must not declare versions"),
        ({"license": ""}, "license"),
    ],
)
def test_invalid_registries(overrides, message):
    with pytest.raises(RegistryError, match=message):
        parse_registry(minimal(**overrides))


def test_duplicate_ids_rejected():
    data = minimal()
    data["corpus"].append(dict(data["corpus"][0]))
    with pytest.raises(RegistryError, match="duplicate id"):
        parse_registry(data)


def test_registry_is_valid_toml():
    with (ROOT / "configs" / "corpora.toml").open("rb") as handle:
        assert tomllib.load(handle)["registry_version"]
