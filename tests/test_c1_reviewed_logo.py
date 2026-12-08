from __future__ import annotations
import hashlib
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from test_safety import base_checkout
import publisher_safety as safety


class ReviewedLogoTests(unittest.TestCase):
    def test_exact_path_and_bytes_only(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td); root = base_checkout(d/'checkout')
            logo = root/'public/brand-logo.svg'; logo.parent.mkdir()
            raw = b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"/></svg>'
            logo.write_bytes(raw)
            with patch.dict(safety.REVIEWED_PUBLIC_ASSETS, {'public/brand-logo.svg': hashlib.sha256(raw).hexdigest()}):
                safety.build_code_tar(root, d/'ok.tar.gz')
                with tarfile.open(d/'ok.tar.gz') as t:
                    self.assertEqual(t.extractfile('public/brand-logo.svg').read(), raw)
                logo.write_bytes(raw+b' ')
                with self.assertRaisesRegex(safety.PublicationBlocked, 'modifiée'):
                    safety.build_code_tar(root, d/'bad.tar.gz')
                logo.write_bytes(raw)
                other = logo.with_name('other.svg'); other.write_bytes(raw)
                with self.assertRaisesRegex(safety.PublicationBlocked, 'hors profil'):
                    safety.build_code_tar(root, d/'other.tar.gz')

    def test_asset_changed_during_packaging_refused(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td); root = base_checkout(d/'checkout')
            logo = root/'public/brand-logo.svg'; logo.parent.mkdir()
            raw = b'<svg/>'; logo.write_bytes(raw)
            original = safety._include_file
            def mutate_after_check(base, path):
                result = original(base, path)
                if path == logo: logo.write_bytes(raw+b'changed')
                return result
            with patch.dict(safety.REVIEWED_PUBLIC_ASSETS, {'public/brand-logo.svg': hashlib.sha256(raw).hexdigest()}), patch.object(safety, '_include_file', side_effect=mutate_after_check):
                with self.assertRaisesRegex(safety.PublicationBlocked, 'pendant le paquetage'):
                    safety.build_code_tar(root, d/'bad.tar.gz')

    def test_other_assets_and_private_payload_still_refused(self):
        self.assertEqual(set(safety.REVIEWED_PUBLIC_ASSETS), {'public/brand-logo.svg'})
        self.assertNotIn('.svg', safety.CODE_SUFFIXES['public'])
        for name in ('public/other.svg','public/data.json','public/private/brand-logo.svg'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as td:
                d = Path(td); root = base_checkout(d/'checkout')
                f = root/name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b'<svg/>')
                with self.assertRaises(safety.PublicationBlocked):
                    safety.build_code_tar(root,d/'bad.tar.gz')
