"""Screen investigation-owned public files without emitting private match values."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re

FOLDERS = (
    'mo-009-structural-analysis',
    'mo-009a-recurring-constructions',
    'mo-009b-compositional-compatibility',
    'mo-009c-identity-under-transformation',
    'mo-010b-cross-corpus-commutativity',
)
EXTRA = (
    'CHANGELOG.md',
    'src/se_math_ops/exploration/structural.py',
    'src/se_math_ops/exploration/mechanisms.py',
    'src/se_math_ops/exploration/cross_corpus.py',
    'src/se_math_ops/visualization/structural_page.py',
    'src/se_math_ops/visualization/mechanisms_page.py',
    'src/se_math_ops/visualization/cross_corpus_page.py',
    'tests/unit/test_structural.py',
    'tests/unit/test_mechanisms.py',
    'tests/unit/test_cross_corpus.py',
    'tests/structural_page_smoke.cjs',
)
PUBLIC_REFERENCE = 'http://www.cs.utexas.edu/users/ai-lab/pub-view.php?PubID=26805'


def main() -> int:
    """Report a bounded scan; retain only relative names and match categories."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--root', type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument('--output', type=Path)
    parser.add_argument('--external-html', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    files = [
        p
        for folder in FOLDERS
        for p in (root / 'exploratory/investigations' / folder).rglob('*')
        if p.is_file() and '__pycache__' not in p.parts
    ]
    files.extend(root / relative for relative in EXTRA)
    output = args.output.resolve() if args.output else None
    files = sorted({p.resolve() for p in files if p.resolve() != output})
    patterns = {
        'windows_absolute_path': r'\b[A-Za-z]:[\\/]+(?!/)[^\s"<>]{2,}',
        'home_path': r'/(?:Users|home)/[^\s"<>]+',
        'local_file_uri': r'file:/{2,}[^\s"<>]+',
        'private_key': r'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',
        'credential_format': r'\bgh[pousr]_[A-Za-z0-9]{20,}|\bsk-[A-Za-z0-9]{24,}',
    }
    for key in ('USERNAME', 'USER', 'COMPUTERNAME', 'HOSTNAME'):
        value = os.environ.get(key, '')
        if len(value) >= 4:
            patterns['environment_identifier_' + key.lower()] = (
                r'(?<![\w])' + re.escape(value) + r'(?![\w])'
            )
    compiled = {k: re.compile(v, re.I) for k, v in patterns.items()}
    records, findings, retained = [], [], []
    labeled = [(p.relative_to(root).as_posix(), p) for p in files]
    if args.external_html:
        labeled.append(('external-deliverable/cross-corpus.html', args.external_html))
    for label, path in labeled:
        raw = path.read_bytes()
        text = raw.decode('utf-8-sig')
        records.append(
            {
                'path': label,
                'bytes': len(raw),
                'sha256': hashlib.sha256(raw).hexdigest(),
            }
        )
        count = text.count(PUBLIC_REFERENCE)
        if count:
            retained.append(
                {'path': label, 'category': 'public_scholarly_url', 'count': count}
            )
            text = text.replace(PUBLIC_REFERENCE, '')
        for category, pattern in compiled.items():
            count = sum(1 for _ in pattern.finditer(text))
            if count:
                findings.append({'path': label, 'category': category, 'count': count})
    result = {
        'scope': 'Declared investigation-owned files and optional delivered HTML; not all repository content.',
        'files_scanned': len(records),
        'findings': findings,
        'retained_scholarly_references': retained,
        'files': records,
        'limitations': 'Pattern screening and manual review do not prove absence of every possible private value. Raw local browser evidence is outside public scope.',
    }
    rendered = json.dumps(result, indent=2) + '\n'
    if output:
        with output.open('x', encoding='utf-8', newline='\n') as handle:
            handle.write(rendered)
    print(json.dumps({'files_scanned': len(records), 'findings': findings}, indent=2))
    return int(bool(findings))


if __name__ == '__main__':
    raise SystemExit(main())
