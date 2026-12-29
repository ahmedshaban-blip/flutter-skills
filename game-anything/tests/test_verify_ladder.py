"""The verification ladder: ga verify, then verify.mjs, then an honest NOT VERIFIED."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'SKILL.md'
VERIFY = ROOT / 'references' / 'verify.md'
STATUS = ROOT / 'scripts' / 'verify_status.py'
FORBIDDEN = ('verified', 'tested', 'working')


class TheLadder(unittest.TestCase):
    def test_ga_verify_comes_first_and_the_script_second(self):
        text = SKILL.read_text(encoding='utf-8')
        first = text.index('`ga verify`')
        second = text.index('`scripts/verify.mjs`', first)
        self.assertLess(first, second)
        self.assertRegex(text, r'(?i)run fails|falls? through|does not run')

    def test_the_third_rung_continues_the_round(self):
        text = SKILL.read_text(encoding='utf-8') + VERIFY.read_text(encoding='utf-8')
        self.assertRegex(text, r'(?i)never stops? the (work|round)')
        self.assertIn('NOT VERIFIED', text)
        self.assertIn('verify_status.py', text)

    def test_the_status_file_is_named_with_its_fields(self):
        text = VERIFY.read_text(encoding='utf-8')
        for needle in ('not-verified.json', 'reason', 'would_settle_it'):
            self.assertIn(needle, text)


class TheStatusFile(unittest.TestCase):
    def run_status(self, *args):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'not-verified.json'
            done = subprocess.run([sys.executable, str(STATUS), '--out', str(out)] + list(args),
                                  capture_output=True, text=True)
            payload = json.loads(out.read_text(encoding='utf-8')) if out.exists() else None
        return done, payload

    def test_both_paths_unavailable_continues_and_says_not_verified(self):
        done, payload = self.run_status('--reason', 'no Node 20 and no browser here',
                                        '--command', 'node scripts/verify.mjs game',
                                        '--tried', 'ga verify')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(payload['status'], 'NOT VERIFIED')
        self.assertIn('no Node 20', payload['reason'])
        self.assertEqual(payload['would_settle_it'], 'node scripts/verify.mjs game')
        self.assertEqual(payload['tried'], ['ga verify'])

    def test_the_status_file_uses_none_of_the_forbidden_words(self):
        _, payload = self.run_status('--reason', 'no browser', '--command', 'node scripts/verify.mjs game')
        text = (payload['reason'] + ' ' + payload['would_settle_it'] + ' ' + ' '.join(payload['tried'])).lower()
        for word in FORBIDDEN:
            self.assertNotIn(word, text, word)

    def test_a_reason_and_a_command_are_required(self):
        done, payload = self.run_status('--reason', '', '--command', 'ga verify')
        self.assertEqual(done.returncode, 2)
        self.assertIsNone(payload)

    def test_a_failed_ga_verify_is_recorded_as_tried(self):
        done, payload = self.run_status('--reason', 'ga verify exited 1', '--command', 'node scripts/verify.mjs game',
                                        '--tried', 'ga verify', '--tried', 'scripts/verify.mjs')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(payload['tried'], ['ga verify', 'scripts/verify.mjs'])


if __name__ == '__main__':
    unittest.main()
