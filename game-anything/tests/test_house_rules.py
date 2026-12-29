"""House rules for the game-anything skill.

Run from the skill folder: python3 -m unittest discover -s tests -v

The 150-line cap does not apply to the game-anything folder: references/ holds the upstream skills
converted to plain reference files and is exempt. Everything we author is still checked here.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'SKILL.md'
REFERENCES = ROOT / 'references'
AUTHORED = [SKILL, REFERENCES / 'verify.md', REFERENCES / 'cli.md', *sorted((ROOT / 'scripts').glob('*.mjs')), *sorted((ROOT / 'tests').glob('*.py'))]
CAP = 150


def frontmatter(text):
    if not text.startswith('---'):
        return {}
    end = text.find('\n---', 3)
    block = text[3:end]
    fields = {}
    for line in block.splitlines():
        match = re.match(r'^([a-z_]+):\s*(.+)$', line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip('"')
    return fields


class Frontmatter(unittest.TestCase):
    def test_skill_md_has_name_and_description(self):
        fields = frontmatter(SKILL.read_text(encoding='utf-8'))
        self.assertEqual(fields.get('name'), 'game-anything')
        self.assertTrue(fields.get('description'))
        self.assertLessEqual(len(fields['description']), 1024)

    def test_name_is_kebab_case(self):
        name = frontmatter(SKILL.read_text(encoding='utf-8'))['name']
        self.assertRegex(name, r'^[a-z0-9]+(-[a-z0-9]+)*$')


class Routing(unittest.TestCase):
    def test_every_reference_is_routed_from_skill_md(self):
        text = SKILL.read_text(encoding='utf-8')
        routed = set(re.findall(r'references/([a-z0-9-]+\.md)', text))
        present = {path.name for path in REFERENCES.glob('*.md')}
        self.assertEqual(present - routed, set(), 'reference files nothing routes to')
        self.assertEqual(routed - present, set(), 'routes that point at no file')

    def test_verify_reference_is_routed(self):
        self.assertIn('references/verify.md', SKILL.read_text(encoding='utf-8'))


class HouseLimit(unittest.TestCase):
    def test_authored_files_stay_under_the_cap(self):
        for path in AUTHORED:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertLessEqual(len(path.read_text(encoding='utf-8').splitlines()), CAP)

    def test_the_exception_is_stated_in_skill_md(self):
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('150-line cap', text)
        self.assertRegex(text, r'references/[^.]*exempt|exempt[^.]*references/')

    def test_the_exception_is_real(self):
        over = [p.name for p in REFERENCES.glob('*.md') if len(p.read_text(encoding='utf-8').splitlines()) > CAP]
        self.assertTrue(over, 'no reference exceeds the cap, so the exemption line is stale')


class Scripts(unittest.TestCase):
    def test_verifier_files_exist(self):
        for name in ('verify.mjs', 'verify-lib.mjs'):
            self.assertTrue((ROOT / 'scripts' / name).is_file(), name)

    def test_verifier_imports_its_library(self):
        text = (ROOT / 'scripts' / 'verify.mjs').read_text(encoding='utf-8')
        self.assertIn("from './verify-lib.mjs'", text)

    def test_verifier_writes_the_report(self):
        text = (ROOT / 'scripts' / 'verify.mjs').read_text(encoding='utf-8')
        for needle in ('verification.json', 'screenshots', 'status', 'notVerified'):
            self.assertIn(needle, text)


if __name__ == '__main__':
    unittest.main()
