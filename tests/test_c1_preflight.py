from __future__ import annotations
import ast
import hashlib
import json
from pathlib import Path
import tempfile
import tarfile
import unittest
from unittest.mock import patch
from test_safety import base_checkout
import publisher_safety as safety
from publisher_preflight import run_preflight, PROJECT


class C1Tests(unittest.TestCase):
    def test_exact_pinned_code_only(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td); root = base_checkout(d/'checkout')
            rel = 'server/integrations/c1-private-external.mjs'
            f = root/rel; f.parent.mkdir(); f.write_bytes(b'export const marker = false;')
            with patch.dict(safety.REVIEWED_PRIVATE_CODE, {rel: hashlib.sha256(f.read_bytes()).hexdigest()}):
                safety.build_code_tar(root, d/'ok.tar.gz')
                with tarfile.open(d/'ok.tar.gz') as t:
                    self.assertEqual(t.extractfile(rel).read(), f.read_bytes())
                f.write_bytes(b'changed')
                with self.assertRaisesRegex(safety.PublicationBlocked, 'modifié'):
                    safety.build_code_tar(root, d/'bad.tar.gz')

    def test_data_and_sensitive_parent_refused(self):
        for rel in ('public/data/catalog.json', 'server/payload.json', 'src/PrivateNotes/x.mjs', 'contracts/snapshot.json'):
            with self.subTest(rel=rel), tempfile.TemporaryDirectory() as td:
                d=Path(td); root=base_checkout(d/'checkout'); f=root/rel
                f.parent.mkdir(parents=True, exist_ok=True); f.write_text('{}')
                with self.assertRaises(safety.PublicationBlocked):
                    safety.build_code_tar(root, d/'bad.tar.gz')

    def test_lock_dependencies_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root=base_checkout(Path(td)); p=root/'package.json'; doc=json.loads(p.read_text())
            doc['dependencies']={'example':'1.0.0'}; p.write_text(json.dumps(doc))
            with self.assertRaisesRegex(safety.PublicationBlocked, 'dependencies'):
                safety.audit_checkout(root)

    def test_local_preflight_success_and_rollback(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); root=base_checkout(d/'checkout')
            r=run_preflight(root,d/'report')
            self.assertEqual(r['status'],'LOCAL_CANDIDATE_VERIFIED')
            self.assertFalse(r['publication_authorized'])
            self.assertEqual(r['rollback']['phase'],'ROLLED_BACK')
            self.assertTrue(r['bundle']['content_empty'])
            self.assertTrue(r['bundle']['deterministic_code'])
            self.assertTrue((d/'report'/r['bundle']['file']).is_file())
            with self.assertRaises(ValueError):run_preflight(root,root/'out')

    def test_missing_lock_yields_report_no_candidate(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); root=base_checkout(d/'checkout'); (root/'package-lock.json').unlink()
            r=run_preflight(root,d/'report')
            self.assertEqual(r['status'],'BLOCKED'); self.assertIsNone(r['bundle'])
            self.assertIn('package-lock.json',r['reason'])
            self.assertEqual(list((d/'report').glob('*.zip')),[])

    def test_gui_has_no_deploy_transfer_path(self):
        source=(PROJECT/'Konstellation_Publisher.pyw').read_text(encoding='utf-8')
        tree=ast.parse(source)
        self.assertNotIn('scp_base',source)
        self.assertNotIn('build_content_tar',source)
        method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_publish')
        self.assertEqual(len(method.body),1)
        self.assertEqual(method.body[0].value.func.id,'assert_live_deploy_permitted')
