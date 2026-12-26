"""Regression tests for publication and talk status checks."""
from datetime import date
import unittest

from check_dates import check_dates


class CheckDatesTests(unittest.TestCase):
    today = date(2026, 11, 7)

    def test_conference(self):
        paper = r'\pub{C19}{MarsLab, 2026, accepted, to appear.}'
        for suffix in ('', ' % review-on: 2026-11-07', ' % review-on: 2026-11-06', ' % review-on: 2026-13-45'):
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, 'C19'):
                check_dates(paper + suffix, self.today)
        check_dates(paper + ' % review-on: 2026-11-08', self.today)

    def test_talk(self):
        talk = r'\talkrow{Feb. 2, 2027}{Domestic}{\textbf{TBA}, workshop.} % review-on: 2027-02-03'
        check_dates(talk, self.today)
        with self.assertRaisesRegex(ValueError, 'TBA'):
            check_dates(talk, date(2027, 2, 3))

    def test_final_record(self):
        paper = r"""\pub{C18}{``\href{https://example.org/accepted}{Upcoming Events,}'' iSpaRo, 2026.}"""
        check_dates(paper, self.today)
        with self.assertRaisesRegex(ValueError, 'unused'):
            check_dates(paper + ' % review-on: 2026-11-06', self.today)


if __name__ == '__main__':
    unittest.main()
