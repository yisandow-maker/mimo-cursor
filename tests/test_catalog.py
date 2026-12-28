"""Exercise one-folder additions, omissions, renaming and self-contained Mac resources."""
from pathlib import Path
import shutil
import tempfile
import unittest

from core.catalog import ROOT, discover, default, layout
from core.export import mac, scenes


class CatalogTests(unittest.TestCase):
    def test_portable_folders(self):
        import json
        from core.packs import manifest, export
        dest=self.path/'distribution'
        export(self.roster,dest)
        self.assertFalse(list(dest.rglob('*.py')))
        for pet in self.roster:
            pack=dest/pet['id']
            self.assertEqual((pack/'pet.json').read_text(encoding='utf8'),manifest(pet))
            if (pet['source']/'pet.json').exists():
                self.assertEqual(json.loads((pet['source']/'pet.json').read_text(encoding='utf8')),
                                 json.loads(manifest(pet)), 'Update metadata with python -m core.packs')
            self.assertEqual(len(list((pack/'cursors').glob('*'))),18)
            for action in pet['clips']:
                self.assertEqual((pack/'actions'/action['image'].name).read_bytes(),action['image'].read_bytes())

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.pets = self.path / 'pets'
        self.roster = discover()
        self.ids = [p['id'] for p in self.roster]

    def add(self, key, new=None):
        target = self.pets / (new or key)
        shutil.copytree(ROOT / 'pets' / key, target)
        return target

    def test_original_roster(self):
        for p in self.roster:
            self.assertEqual(len(set(p['gallery'])), len(p['gallery']))
            self.assertTrue(set(p['manual']).isdisjoint(p['idle']))
            self.assertEqual(len(scenes(p)), len(p['idle']))
            if p['id'] == 'qiuqiu':
                clips = {a['id']: i for i, a in enumerate(p['clips'], 19)}
                self.assertIn(clips['prank'], p['manual'])
                for key in ['book','basin','sploot','knead','scratch']:
                    self.assertIn(clips[key]-16, scenes(p))
        if 'ginger' in self.ids:
            self.assertEqual(self.ids[default(self.roster)], 'ginger')

    def test_each_pet_in_isolation(self):
        for key in self.ids:
            with self.subTest(key=key):
                folder = self.add(key)
                roster = discover(self.pets)
                self.assertEqual([p['id'] for p in roster], [key])
                self.assertEqual(default(roster), 0)
                p = roster[0]
                dest = self.path / key / 'Resources'
                mac(roster, dest)
                for strip,_ in layout(p):
                    self.assertEqual((dest/'Starter'/key/'sprites'/f'{strip}.png').read_bytes(),
                                     (folder / 'sprites' / (strip+'.png')).read_bytes())
                self.assertEqual((dest/'Starter'/key/'sprites/slide.png').exists(), p['tug'])
                folder.rename(self.path / key / 'removed')
        with self.assertRaises(ValueError):
            discover(self.pets)

    def test_directory_copy_is_a_distinct_pet(self):
        key = self.ids[0]
        self.add(key)
        self.add(key, 'copy-of-pet')
        roster = discover(self.pets, ['copy-of-pet', key])
        self.assertEqual([p['id'] for p in roster], ['copy-of-pet', key])
        for field in ['theme','name']:
            self.assertNotEqual(roster[0][field], roster[1][field])
        self.assertEqual(roster[0]['labels'], roster[1]['labels'])
        with self.assertRaises(ValueError):
            discover(self.pets, [key, key])

    def test_missing_art_stops_build(self):
        folder = self.add(self.ids[0])
        (folder / 'sprites/pounce.png').unlink()
        with self.assertRaisesRegex(FileNotFoundError, 'pounce.png'):
            discover(self.pets)

    def test_roam_profiles(self):
        by_id = {p['id']: p['roam'] for p in self.roster}
        if 'ginger' in by_id and 'schnauzer' in by_id:
            lazy, active = by_id['ginger'], by_id['schnauzer']
            self.assertGreater(lazy[0], active[1])
            self.assertLess(lazy[2], active[2])
            self.assertGreater(lazy[3], active[3])
        folder = self.add(self.ids[0])
        with (folder/'pet.py').open('a',encoding='utf8') as definition:
            definition.write('\nCompanion.roam = (60, 20, 120, 0)\n')
        with self.assertRaises(ValueError):
            discover(self.pets)

    def test_tug_grip(self):
        import json
        from core.packs import manifest
        folder=self.add('schnauzer')
        def pack():
            return json.loads(manifest(discover(self.pets)[0]))
        self.assertEqual(pack()['tug_grip_y'],16)
        source=folder/'pet.py'
        with source.open('a',encoding='utf8') as out:
            out.write('\ndel Companion.tug_grip_y\n')
        self.assertNotIn('tug_grip_y',pack())
        with source.open('a',encoding='utf8') as out:
            out.write('Companion.tug_grip_y=128\n')
        with self.assertRaises(ValueError):
            pack()

    def test_cursor_chance(self):
        by_id = {p['id']: p['cursor_pounce'] for p in self.roster}
        if 'ginger' in by_id and 'schnauzer' in by_id:
            self.assertLess(by_id['ginger'], by_id['schnauzer'])
        folder = self.add(self.ids[0])
        with (folder/'pet.py').open('a',encoding='utf8') as definition:
            definition.write('\nCompanion.cursor_pounce = 101\n')
        with self.assertRaises(ValueError):
            discover(self.pets)
