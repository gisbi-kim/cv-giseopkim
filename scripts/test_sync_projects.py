"""Exercise the APRL project import without modifying the real CV."""
from datetime import date
import unittest

from sync_projects import HEADINGS, update

BASE = 'Intro\n' + ''.join(
    '\\subsection{' + heading + '}\n\\begin{fundedtable}\n\\end{fundedtable}\n'
    for heading in HEADINGS) + 'Outro\n'


def card(name='Test', period='2026.12 - 2027.02 (+2y)', status='Current'):
    return f"""<article class="project-card"><div class="publication-body">
        <span class="pub-badge project-{status.lower()}">{status}</span><h3>{name}</h3>
        <div class="publication-meta">
        <span><b>Role</b>Participant (Co-PI slot)</span>
        <span><b>Period</b>{period}</span>
        <span><b>Funding Source</b>R&amp;D</span>
        <span><b>Title</b>Test 50% #1</span></div></div></article>"""


class Projects(unittest.TestCase):
    today = date(2027, 2, 28)

    def test_new_and_repeat(self):
        html = card() + card('New', '2027.01 – 2028.05')
        result = update(BASE, html, self.today)
        self.assertTrue(result.startswith('Intro\n') and result.endswith('Outro\n'))
        self.assertLess(result.index('{New}'), result.index('{Test}'))
        self.assertIn(r'{Participant}{Dec. 2026--Feb. 2027 (+2~years)}{R\&D}', result)
        self.assertIn(r'Test 50\% \#1', result)
        self.assertEqual(update(result, html, self.today), result)

    def test_calendar_and_extension(self):
        march = date(2027, 3, 1)
        current = update(BASE, card(), self.today)
        self.assertIn('{Test}', current.split('Completed Projects')[0])
        done = update(current, card(), march)
        self.assertIn('{Test}', done.split('Completed Projects')[1])
        renewed = update(done, card(period='2026.12 - 2029.02'), march)
        self.assertIn('Feb. 2029', renewed.split('Completed Projects')[0])
        self.assertEqual(renewed.count('{Test}'), 1)

    def test_year_and_early_close(self):
        html = card(period='2025 - 2027')
        self.assertIn('{Test}', update(BASE, html, date(2027, 12, 31)).split('Completed Projects')[0])
        self.assertIn('{Test}', update(BASE, html, date(2028, 1, 1)).split('Completed Projects')[1])
        self.assertIn('{Test}', update(BASE, card(status='Completed'), self.today).split('Completed Projects')[1])

    def test_fail_closed(self):
        for html in ('', card() * 2, card(period='2027.13 - 2029.03'), card(period='2027 - 2025'),
                     card(period='TBA'), card(name=r'\input{file}'), card().replace('Title', 'Unknown')):
            with self.subTest(html=html), self.assertRaises(ValueError):
                update(BASE, html, self.today)
        with self.assertRaises(ValueError):
            update(update(BASE, card() + card('Second'), self.today), card(), self.today)


if __name__ == '__main__':
    unittest.main()
