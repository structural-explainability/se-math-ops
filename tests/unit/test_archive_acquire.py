from datetime import UTC, datetime
import gzip
import hashlib
import io
import tarfile
import tomllib

import pytest

from se_math_ops.acquisition import acquire as acq
from se_math_ops.acquisition import pins as pinlist
from se_math_ops.acquisition.registry import RegistryError, parse_registry
from se_math_ops.paths import Layout

FILES = {
    "Lib.lean": b"import Lib.A\n",
    "Lib/A.lean": b"theorem a : True := trivial\n",
    "LICENSE": b"license text\n",
    "other/skip.txt": b"not pinned\n",
}
REVISION = "0123456789abcdef0123456789abcdef01234567"
NOW = datetime(2026, 12, 7, 12, 0, tzinfo=UTC)


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(
        b"blob %d\0" % len(data) + data, usedforsecurity=False
    ).hexdigest()


def tree(files=FILES):
    entries: list[dict] = [{"path": "Lib", "type": "tree", "sha": "0" * 40}]
    entries += [
        {"path": p, "type": "blob", "size": len(b), "sha": blob_sha1(b)}
        for p, b in files.items()
    ]
    return {"tree": entries, "truncated": False}


def tarball(files=FILES, prefix="repo-abc/") -> bytes:
    buffer = io.BytesIO()
    # WHY: a fixed gzip mtime, so two calls give the same bytes even when
    # they fall in different seconds.
    with (
        gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as gz,
        tarfile.open(fileobj=gz, mode="w") as tar,
    ):
        tar.addfile(tarfile.TarInfo(prefix.rstrip("/")))
        for path, data in files.items():
            info = tarfile.TarInfo(prefix + path)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def setup(tmp_path):
    registry = parse_registry(
        {
            "corpus": [
                {
                    "id": "toy",
                    "title": "Toy",
                    "status": "implemented",
                    "representation": "r",
                    "upstream": "https://example.org/toy",
                    "license": "MIT",
                    "license_evidence": "e",
                    "redistribution": "permitted",
                    "version": [
                        {
                            "id": "v1",
                            "revision": REVISION,
                            "archive": {
                                "url": "https://example.org/toy.tar.gz",
                                "format": "tar.gz",
                            },
                            "pins": {
                                "path": "corpus/manifests/toy/v1.pins.tsv",
                                "source": "github:owner/toy",
                                "include": [
                                    {"pattern": "Lib.lean", "role": "source"},
                                    {"pattern": "Lib/**/*.lean", "role": "source"},
                                    {"pattern": "LICENSE", "role": "license"},
                                ],
                            },
                        }
                    ],
                }
            ]
        }
    )
    corpus = registry.get("toy")
    return Layout(tmp_path), corpus, corpus.version()


def pin(layout, corpus, version, files=FILES):
    calls = []

    def fetch(url):
        calls.append(url)
        return tree(files)

    path, pins, written = pinlist.write(layout.root, corpus.id, version, fetch=fetch)
    return path, pins, written, calls


def fetcher(data: bytes, calls: list[str]):
    def fetch(url):
        calls.append(url)
        yield data[:10]
        yield data[10:]

    return fetch


def test_registry_rejects_mixed_or_partial_archive_versions():
    base = {
        "id": "x",
        "title": "X",
        "status": "implemented",
        "representation": "r",
        "upstream": "u",
        "license": "l",
        "license_evidence": "e",
        "redistribution": "r",
    }
    archive = {"url": "https://e/x.tgz", "format": "tar.gz"}
    pins = {
        "path": "p",
        "source": "github:o/r",
        "include": [{"pattern": "*", "role": "source"}],
    }
    for version, message in (
        ({"archive": archive}, "requires pins"),
        ({"archive": archive, "pins": pins, "file": [{"path": "a"}]}, "not both"),
        (
            {"archive": {**archive, "format": "zip"}, "pins": pins},
            "unknown archive format",
        ),
        ({"archive": {**archive, "url": "http://e/x"}, "pins": pins}, "https"),
        ({"archive": archive, "pins": {**pins, "include": []}}, "at least one include"),
    ):
        data = {
            "corpus": [{**base, "version": [{"id": "v", "revision": "r", **version}]}]
        }
        with pytest.raises(RegistryError, match=message):
            parse_registry(data)


def test_pin_select_render_parse_roundtrip(tmp_path):
    layout, corpus, version = setup(tmp_path)
    path, pins, written, calls = pin(layout, corpus, version)
    assert written
    assert calls == [
        f"https://api.github.com/repos/owner/toy/git/trees/{REVISION}?recursive=1"
    ]
    assert [(p.path, p.role) for p in pins] == [
        ("LICENSE", "license"),
        ("Lib.lean", "source"),
        ("Lib/A.lean", "source"),
    ]
    header, parsed = pinlist.parse(path.read_text(encoding="utf-8"))
    assert header["revision"] == REVISION and parsed == pins
    # Re-pinning against the same tree confirms; a different tree is refused.
    assert pin(layout, corpus, version)[2] is False
    changed = {**FILES, "Lib/A.lean": b"changed\n"}
    with pytest.raises(pinlist.PinsError, match="differs"):
        pin(layout, corpus, version, changed)


def test_pins_reject_truncated_tree_and_unsafe_paths(tmp_path):
    layout, corpus, version = setup(tmp_path)
    with pytest.raises(pinlist.PinsError, match="truncated"):
        pinlist.write(
            layout.root,
            corpus.id,
            version,
            fetch=lambda url: {"tree": [], "truncated": True},
        )
    with pytest.raises(pinlist.PinsError, match="malformed"):
        pinlist.parse(
            "# schema=se-math-ops/pins/0.1.0\n# files=1\n"
            "path\trole\tbytes\tgit_blob_sha1\n../x\tsource\t1\t" + "a" * 40 + "\n"
        )
    with pytest.raises(RegistryError, match="github:owner/name"):
        pinlist.github_repository("gitlab:owner/name")


def test_acquire_archive_extracts_only_pins_and_records_checksums(tmp_path):
    layout, corpus, version = setup(tmp_path)
    pin(layout, corpus, version)
    calls: list[str] = []
    log, manifest_path = acq.acquire(
        layout, corpus, version, fetcher=fetcher(tarball(), calls), now=lambda: NOW
    )
    assert calls == ["https://example.org/toy.tar.gz"]
    raw = layout.raw_dir("toy", "v1")
    assert (raw / "Lib" / "A.lean").read_bytes() == FILES["Lib/A.lean"]
    assert not (raw / "other").exists()
    assert not list(raw.parent.glob("*.part"))
    manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema"] == acq.ARCHIVE_MANIFEST_SCHEMA
    assert manifest["files"] == 3
    assert manifest["retrieved_at"] == "2026-12-07T12:00:00Z"
    assert (
        manifest["archive"]["observed_sha256"] == hashlib.sha256(tarball()).hexdigest()
    )
    checksums = acq.checksums_path(layout, "toy", "v1").read_text(encoding="utf-8")
    assert checksums.splitlines()[0] == (
        f"{hashlib.sha256(FILES['LICENSE']).hexdigest()}  LICENSE"
    )
    assert acq.verify(layout, corpus, version) == []

    # A second run downloads nothing and confirms the manifest.
    calls.clear()
    log, _ = acq.acquire(layout, corpus, version, fetcher=fetcher(b"", calls))
    assert calls == []
    assert any("confirmed, unchanged" in line for line in log)


def test_acquire_archive_rejects_tampered_or_missing_members(tmp_path):
    layout, corpus, version = setup(tmp_path)
    pin(layout, corpus, version)
    tampered = tarball({**FILES, "Lib/A.lean": b"theorem a : False := sorry\n"})
    with pytest.raises(
        acq.AcquisitionError, match="Lib/A.lean: extracted bytes rejected"
    ):
        acq.acquire(layout, corpus, version, fetcher=fetcher(tampered, []))
    missing = tarball({k: v for k, v in FILES.items() if k != "LICENSE"})
    with pytest.raises(acq.AcquisitionError, match="1 pinned files not found"):
        acq.acquire(layout, corpus, version, fetcher=fetcher(missing, []))
    assert not layout.manifest_path("toy", "v1").exists()


def test_acquire_archive_budget(tmp_path):
    layout, corpus, version = setup(tmp_path)
    pin(layout, corpus, version)
    with pytest.raises(acq.AcquisitionError, match="exceeded budget"):
        acq.acquire(
            layout, corpus, version, fetcher=fetcher(tarball(), []), max_bytes=20
        )
    assert not list(layout.raw_dir("toy", "v1").parent.glob("*.part"))


def test_local_change_is_detected_and_manifest_kept(tmp_path):
    layout, corpus, version = setup(tmp_path)
    pin(layout, corpus, version)
    acq.acquire(layout, corpus, version, fetcher=fetcher(tarball(), []))
    target = layout.raw_dir("toy", "v1") / "Lib" / "A.lean"
    target.write_bytes(b"edited locally\n")
    problems = acq.verify(layout, corpus, version)
    assert any("Lib/A.lean: size" in p for p in problems)
    # Re-acquisition restores the pinned bytes and confirms the record.
    log, _ = acq.acquire(layout, corpus, version, fetcher=fetcher(tarball(), []))
    assert target.read_bytes() == FILES["Lib/A.lean"]
    assert any("confirmed, unchanged" in line for line in log)
