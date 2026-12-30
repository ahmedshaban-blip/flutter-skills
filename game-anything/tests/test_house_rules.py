"""House rules for the game-anything skill.

Run from the skill folder: python3 -m unittest discover -s tests -v

Skills carry no line cap, so nothing in this folder is checked for length: references/ holds the
upstream skills converted to plain reference files, and everything we author is checked for shape.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'SKILL.md'
REFERENCES = ROOT / 'references'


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


class NoLineCap(unittest.TestCase):
    def test_the_skill_says_skills_carry_no_line_cap(self):
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('Skills carry no line cap', text)
        self.assertIn('converted to plain reference files', text)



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
