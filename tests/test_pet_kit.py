"""Run creator checks on real portable exports and malformed in-memory copies."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from core.catalog import discover
from core.packs import export
from core.pet_kit import TOOLS, render


class CreatorKitTests(unittest.TestCase):
    def test_offline_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            render(discover(), dest)
            page = (dest/'宠物包规范与检查.html').read_text(encoding='utf8')
            self.assertNotIn('<script src=', page)
            self.assertNotIn('@RULES@', page)
            self.assertIn('MimoPack.check', page)
            self.assertIn('sprites/slide.png', page)

    @unittest.skipUnless(shutil.which('node'), 'Requires Node.js for the offline checker')
    def test_exports_and_invalid_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            pets = discover()
            export(pets, dest)
            subprocess.run(['node', TOOLS/'check.cjs', *sorted(dest.iterdir())], check=True)
            subprocess.run(['node', TOOLS/'test.cjs', dest/pets[0]['id']], check=True)
