"""Recompute final-v2 analytical/HTML bytes without overwriting research runs.

Run from repository root with ``uv run --no-sync python
exploratory/investigations/mo-009-structural-analysis/reproduce.py``.
The command prints JSON; redirect to a new file when preserving a new check.
"""

import ctypes
import hashlib
import json
from pathlib import Path
import sys
import time

from se_math_ops.exploration.structural import analyze, digest, load_snapshot
from se_math_ops.visualization.structural_page import render_html


def peak_working_set() -> int | None:
    """Read Windows process peak resident bytes, or report unavailable."""
    if sys.platform != 'win32':
        return None

    class Counters(ctypes.Structure):
        _fields_ = [
            ('cb', ctypes.c_ulong),
            ('PageFaultCount', ctypes.c_ulong),
            ('PeakWorkingSetSize', ctypes.c_size_t),
            ('WorkingSetSize', ctypes.c_size_t),
            ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
            ('QuotaPagedPoolUsage', ctypes.c_size_t),
            ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
            ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
            ('PagefileUsage', ctypes.c_size_t),
            ('PeakPagefileUsage', ctypes.c_size_t),
        ]

    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    psapi = ctypes.WinDLL('psapi', use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(Counters),
        ctypes.c_ulong,
    ]
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    if not psapi.GetProcessMemoryInfo(
        kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb
    ):
        return None
    return counters.PeakWorkingSetSize


def main() -> None:
    """Verify saved results against a fresh computation and raw source hash."""
    started, cpu = time.perf_counter(), time.process_time()
    investigation = Path(__file__).resolve().parent
    root = investigation.parents[2]
    directory = root / 'corpus/derived/metamath-set-mm/2026-12-07-22572c1d'
    graph, inventory, sections = load_snapshot(directory)
    saved_path = investigation / 'runs/final-v2/analysis.json'
    saved = json.loads(saved_path.read_text(encoding='utf-8'))
    fresh = analyze(graph, vocabulary=300)
    # Bind the same source envelope only after confirming inputs match.
    assert inventory['input_sha256'] == saved['input_sha256']
    assert inventory['source'] == saved['source']
    for key in ('source', 'input_sha256', 'manifest', 'validation'):
        fresh[key] = saved[key]
    assert digest(root / saved['manifest']['path']) == saved['manifest']['sha256']
    assert inventory['validation'] == saved['validation']
    fresh['neighborhood_examples'] = {
        name: graph.traverse(name)
        for name in ('id', 'syl', 'syl5', 'mp2', 'addcom', 'mulcom')
    }
    json_bytes = (json.dumps(fresh, ensure_ascii=False, indent=2) + '\n').encode(
        'utf-8'
    )
    html_bytes = render_html(graph, fresh, sections).encode('utf-8')
    # Path.write_text uses native newlines; compare decoded text cross-platform.
    checks = {
        'analysis_text_identical': json_bytes.decode('utf-8')
        == saved_path.read_text(encoding='utf-8'),
        'html_text_identical': html_bytes.decode('utf-8')
        == (saved_path.parent / 'observatory.html').read_text(encoding='utf-8'),
        'raw_source_sha256_matches': digest(
            root / 'corpus/raw/metamath-set-mm/2026-12-07-22572c1d/set.mm'
        )
        == saved['source']['sha256'],
    }
    results = {
        'checks': checks,
        'wall_seconds': time.perf_counter() - started,
        'cpu_seconds': time.process_time() - cpu,
        'peak_working_set_bytes': peak_working_set(),
        'analysis_utf8_lf_sha256': hashlib.sha256(json_bytes).hexdigest(),
        'html_utf8_lf_sha256': hashlib.sha256(html_bytes).hexdigest(),
    }
    print(json.dumps(results, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
