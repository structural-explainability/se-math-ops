from datetime import UTC, datetime
import hashlib

import pytest

from se_math_ops.acquisition import acquire as acq
from se_math_ops.acquisition.registry import parse_registry
from se_math_ops.paths import Layout


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(
        b"blob %d\0" % len(data) + data, usedforsecurity=False
    ).hexdigest()


def make(tmp_path, data: bytes, *, blob: str | None = None):
    registry = parse_registry(
        {
            "corpus": [
                {
                    "id": "toy",
                    "title": "Toy",
                    "status": "implemented",
                    "representation": "r",
                    "upstream": "https://example.org/toy",
                    "license": "CC0-1.0",
                    "license_evidence": "e",
                    "redistribution": "permitted",
                    "version": [
                        {
                            "id": "v1",
                            "revision": "rev1",
                            "file": [
                                {
                                    "path": "toy.mm",
                                    "url": "https://example.org/toy.mm",
                                    "role": "source",
                                    "bytes": len(data),
                                    "git_blob_sha1": blob or blob_sha1(data),
                                }
                            ],
                        }
                    ],
                }
            ]
        }
    )
    corpus = registry.get("toy")
    return Layout(tmp_path), corpus, corpus.version()


def fetcher_for(data: bytes, calls: list[str]):
    def fetch(url):
        calls.append(url)
        yield data[:2]
        yield data[2:]

    return fetch


FIXED = lambda: datetime(2026, 12, 7, 12, 0, tzinfo=UTC)  # noqa: E731


def test_acquire_writes_bytes_and_manifest(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes)
    calls: list[str] = []
    log, manifest = acq.acquire(
        layout, corpus, version, fetcher=fetcher_for(mini_bytes, calls), now=FIXED
    )
    assert calls == ["https://example.org/toy.mm"]
    assert (layout.raw_dir("toy", "v1") / "toy.mm").read_bytes() == mini_bytes
    recorded = acq.read_manifest(manifest)
    assert recorded["retrieved_at"] == "2026-12-07T12:00:00Z"
    assert recorded["file"][0]["sha256"] == hashlib.sha256(mini_bytes).hexdigest()
    assert recorded["file"][0]["git_blob_sha1"] == blob_sha1(mini_bytes)
    assert any(line.startswith("download") for line in log)
    assert acq.verify(layout, corpus, version) == []


def test_acquire_is_idempotent_and_preserves_first_manifest(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes)
    calls: list[str] = []
    _, manifest = acq.acquire(
        layout, corpus, version, fetcher=fetcher_for(mini_bytes, calls), now=FIXED
    )
    first = manifest.read_bytes()
    later = lambda: datetime(2030, 1, 1, tzinfo=UTC)  # noqa: E731
    log, _ = acq.acquire(
        layout, corpus, version, fetcher=fetcher_for(mini_bytes, calls), now=later
    )
    assert len(calls) == 1
    assert manifest.read_bytes() == first
    assert any("confirmed" in line for line in log)


def test_rejects_bytes_that_do_not_match_upstream_blob(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes, blob="0" * 40)
    with pytest.raises(acq.AcquisitionError, match="git blob"):
        acq.acquire(
            layout, corpus, version, fetcher=fetcher_for(mini_bytes, []), now=FIXED
        )
    assert not (layout.raw_dir("toy", "v1") / "toy.mm").exists()
    assert not (layout.raw_dir("toy", "v1") / "toy.mm.part").exists()


def test_budget_refuses_large_download(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes)
    with pytest.raises(acq.AcquisitionError, match="exceeds budget"):
        acq.acquire(
            layout, corpus, version, fetcher=fetcher_for(mini_bytes, []), max_bytes=10
        )


def test_verify_detects_tampering(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes)
    acq.acquire(layout, corpus, version, fetcher=fetcher_for(mini_bytes, []), now=FIXED)
    path = layout.raw_dir("toy", "v1") / "toy.mm"
    path.write_bytes(mini_bytes.replace(b"Modus", b"modus"))
    problems = acq.verify(layout, corpus, version)
    assert any("git blob" in p for p in problems)
    assert any("differs from manifest" in p for p in problems)
    with pytest.raises(acq.AcquisitionError, match="disagree"):
        # Re-download yields original bytes, but a tampered manifest would not
        # be overwritten; simulate by editing the manifest hash.
        manifest = layout.manifest_path("toy", "v1")
        manifest.write_text(manifest.read_text().replace("sha256 = \"", "sha256 = \"0"))
        acq.acquire(
            layout, corpus, version, fetcher=fetcher_for(mini_bytes, []), now=FIXED
        )


def test_plan_needs_no_network(tmp_path, mini_bytes):
    layout, corpus, version = make(tmp_path, mini_bytes)
    planned = acq.plan(layout, corpus, version)
    assert [(p.present, p.verified) for p in planned] == [(False, False)]


def test_http_fetcher_refuses_plain_http():
    with pytest.raises(acq.AcquisitionError, match="non-HTTPS"):
        next(acq.http_fetcher("http://example.org/x"))
