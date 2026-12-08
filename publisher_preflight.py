"""C1: local code-only candidate and offline rollback proof; no network or deployment."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import tempfile
import zipfile

from deploy_remote import verify_bundle
from publisher_bundle import prepare_bundle
from publisher_safety import (PublicationBlocked, assert_live_deploy_permitted,
                              audit_checkout, build_code_tar, digest_file)
from publisher_transaction import rehearsal

PROJECT = Path(__file__).resolve().parent
EXPECTED = {'manifest.json', 'code.tar.gz', 'content.tar.gz', 'runtime/Dockerfile',
            'runtime/docker-compose.yml', 'deploy_remote.py', 'publisher_transaction.py'}


def run_preflight(checkout: Path, output: Path, project: Path = PROJECT) -> dict:
    checkout, project, output = (p.resolve() for p in (checkout, project, output))
    if any(output.is_relative_to(p) or p.is_relative_to(output) for p in (checkout, project)):
        raise ValueError('Output must be separate from source repositories')
    output.mkdir(parents=True, exist_ok=False)
    report = {'format': 'publisher.c1-local-preflight/1', 'mode': 'LOCAL_ONLY',
              'publication_authorized': False, 'qualification': 'NOT_VERIFIED',
              'live_deployment': 'BLOCKED', 'checkout_audit': None,
              'bundle': None, 'rollback': None, 'status': 'BLOCKED'}
    try:
        try:
            assert_live_deploy_permitted()
        except PublicationBlocked:
            pass
        else:
            raise RuntimeError('Live deployment guard failed')
        report['rollback'] = rehearsal('public')
        if report['rollback']['phase'] != 'ROLLED_BACK' or report['rollback']['active'] != 'previous-release':
            raise RuntimeError('Offline rollback not verified')
        report['checkout_audit'] = audit_checkout(checkout)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
        with tempfile.TemporaryDirectory(prefix='publisher-c1-') as td:
            tmp = Path(td)
            target = tmp/'candidate.zip'
            result = prepare_bundle(checkout=checkout, project=project, target=target, release_id=stamp)
            extracted = tmp/'verified'
            extracted.mkdir()
            with zipfile.ZipFile(target) as z:
                names = z.namelist()
                if len(names) != len(EXPECTED) or set(names) != EXPECTED:
                    raise RuntimeError('Unexpected bundle members')
                for name in names:
                    path = extracted/name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(name) as source, path.open('xb') as dest:
                        shutil.copyfileobj(source, dest)
            verified = verify_bundle(extracted, stamp)
            repeat = build_code_tar(checkout, tmp/'repeat.tar.gz')
            if verified['code_sha256'] != repeat['archive_sha256']:
                raise RuntimeError('Code changed or non-reproducible archive')
            if result['sha256'] != digest_file(target):
                raise RuntimeError('Bundle changed after verification')
            destination = output/'CANDIDATE-CODE-ONLY-NOT-AUTHORIZED.zip'
            staged = destination.with_suffix('.tmp')
            try:
                with target.open('rb') as source, staged.open('xb') as dest:
                    shutil.copyfileobj(source, dest)
                if digest_file(staged) != result['sha256']:
                    raise RuntimeError('Output digest mismatch')
                os.replace(staged, destination)
            finally:
                staged.unlink(missing_ok=True)
            report['bundle'] = {'file': destination.name, 'sha256': result['sha256'],
                                'release_id': stamp, 'code_sha256': verified['code_sha256'],
                                'code_files': repeat['included_files'], 'content_empty': True,
                                'deterministic_code': True, 'manifest_verified': True}
            report['status'] = 'LOCAL_CANDIDATE_VERIFIED'
    except (PublicationBlocked, OSError, ValueError, RuntimeError) as exc:
        report['reason'] = str(exc)
    finally:
        with (output/'C1-PUBLISHER-REPORT.json').open('x', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            f.write('\n')
    return report


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkout', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    result = run_preflight(a.checkout, a.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print('Rapport:', a.output/'C1-PUBLISHER-REPORT.json')
    return 0 if result['status'] == 'LOCAL_CANDIDATE_VERIFIED' else 2


if __name__ == '__main__':
    raise SystemExit(main())
