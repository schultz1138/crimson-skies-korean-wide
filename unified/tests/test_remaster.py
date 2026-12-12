"""Offline RC1 regression checks. No owned files or downloaded programs required."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rc_payload
import release
import remaster_tables as tables


class RemasterTests(unittest.TestCase):
    def test_delta_inventory_and_content(self):
        root = rc_payload.ROOT
        overlay = release.load(root / 'overlay.json')
        self.assertEqual(overlay['release'], release.NEXT_RELEASE)
        self.assertEqual(overlay['sourceManifest'], release.BASE_MANIFEST)
        self.assertEqual(overlay['verifiedPayload'], rc_payload.PAYLOAD)
        self.assertEqual(len(overlay['patches']), 35)
        paths = {p.relative_to(root).as_posix(): release.sha(p)
                 for p in (root / 'patches').iterdir()}
        self.assertEqual(paths, overlay['patches'])
        edges = {e['path']: e['sha256'] for row in overlay['files'].values() for e in row['edges']}
        self.assertTrue(paths.items() <= edges.items())

    def test_catalogs(self):
        self.assertEqual(tables.check_catalogs(), dict(radio=579, cinematicCues=124, tutorial=42))
        for r in release.load(rc_payload.ROOT / 'radio.json'):
            self.assertTrue(0 <= r['startFrame'] < r['endFrame'] and r['rate'] > 0)
            self.assertRegex(r['sha256'], r'^[0-9a-f]{64}$')
        for cues in release.load(rc_payload.ROOT / 'movies.json').values():
            for cue in cues:
                self.assertTrue(cue['start'] <= cue['activeStart'] < cue['activeEnd'] <= cue['end'])

    def test_wrong_page_is_rejected(self):
        def edited(path):
            result = release.load(path)
            if path.name == 'movie-pages.json':
                result[0]['lines'][0] += ' Wrong'
            return result
        with patch.object(tables, 'load', side_effect=edited):
            with self.assertRaisesRegex(ValueError, 'script mismatch'):
                tables.check_catalogs()

    def test_both_styles_roundtrip(self):
        for style, count in [('original', 1901), ('dub', 1905)]:
            self.assertEqual(tables.check_table(style), dict(lookups=1805, parts=count))

    def test_pre_2612_addresses_are_rejected(self):
        for style, (path, _, _) in tables.TABLES.items():
            stale, _ = tables.packed(release.load(path)['entries'], tables.native.AUTO_RVA)
            with self.assertRaisesRegex(ValueError, 'caption bytes differ'):
                tables.check_table(style, stale)

    def test_missing_delta_is_rejected_before_output(self):
        overlay = release.load(rc_payload.ROOT / 'overlay.json')
        overlay['patches'].popitem()
        manifest = dict(supportedPackage=dict(version=rc_payload.GAME),
                        releaseId='CrimsonSkies-Unified-0.14.2-alpha.1')
        with patch.object(rc_payload, 'load', return_value=overlay):
            with self.assertRaisesRegex(ValueError, 'Incomplete remaster delta'):
                rc_payload.assemble(None, None, manifest, {})


if __name__ == '__main__':
    unittest.main()
