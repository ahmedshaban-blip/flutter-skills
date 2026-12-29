"""The creation mode is asked once, up front, and reaches ga start explicitly."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'SKILL.md'
START = ROOT / 'references' / 'start.md'
KICKOFF = ROOT / 'references' / 'kickoff-interview.md'


class ModeQuestion(unittest.TestCase):
    def test_skill_md_asks_the_mode_before_any_design_work(self):
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('Native or Guided', text)
        self.assertIn('--mode native', text)
        self.assertIn('--mode guided', text)
        ask = text.index('Native or Guided')
        for later in ('## The rules that always apply', '## Run a round', '## Routing table'):
            self.assertLess(ask, text.index(later), 'the mode question comes after %s' % later)

    def test_the_question_is_asked_once_and_remembered(self):
        text = SKILL.read_text(encoding='utf-8')
        self.assertRegex(text, r'(?i)do not ask again')
        self.assertRegex(text, r'(?i)keep it for that project|remember')

    def test_both_modes_are_described_in_one_line_each(self):
        text = SKILL.read_text(encoding='utf-8')
        for phrase in ('starts from the brief', 'reviews design, style and the first playable'):
            self.assertIn(phrase, text)


class ModeReachesStart(unittest.TestCase):
    def test_start_passes_the_chosen_mode(self):
        text = START.read_text(encoding='utf-8')
        self.assertIn('--mode native', text)
        self.assertIn('--mode guided', text)
        self.assertRegex(text, r'(?i)mode the owner chose')

    def test_auto_is_not_the_only_path(self):
        for path in (SKILL, START):
            text = path.read_text(encoding='utf-8')
            self.assertNotIn('--mode auto` with the exact active model', text)
            self.assertRegex(text, r'(?i)never pass .?--mode auto|never `--mode auto`')

    def test_an_explicit_choice_wins(self):
        text = SKILL.read_text(encoding='utf-8') + START.read_text(encoding='utf-8')
        self.assertRegex(text, r'(?i)explicit (choice|mode)')


class InterviewCap(unittest.TestCase):
    def test_the_kickoff_interview_still_caps_at_four(self):
        text = KICKOFF.read_text(encoding='utf-8')
        self.assertRegex(text, r'at most four questions')
        self.assertRegex(text, r'four-question cap')

    def test_the_mode_is_not_reopened_in_the_interview(self):
        text = KICKOFF.read_text(encoding='utf-8')
        self.assertRegex(text, r'(?i)creation mode is not one of these questions')
        self.assertRegex(text, r'(?i)do not reopen it here')


if __name__ == '__main__':
    unittest.main()
