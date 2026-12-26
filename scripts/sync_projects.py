"""Refresh both CV project tables from APRL's public English project cards."""
import argparse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re

from bs4 import BeautifulSoup

TEX = Path(__file__).resolve().parents[1] / 'main.tex'
MONTHS = 'Jan. Feb. Mar. Apr. May Jun. Jul. Aug. Sep. Oct. Nov. Dec.'.split()
HEADINGS = ('Ongoing Projects', 'Completed Projects')
# Preserve CV display names where the website uses a shorter label.
NAMES = {
    'Start-up': 'DGIST Start-up Research',
    'P2P': 'P2P Autonomous Driving Platform',
    'Basic Research Laboratory (Exploratory Type)': 'Basic Research Laboratory, Exploratory Type',
    'NRF Early-career Research Program (Type B)': 'AIMS: Memory-Augmented Spatial Intelligence',
}


def escape(value):
    if re.search(r'[\\{}^~<>]', value):
        raise ValueError('Unsupported project text. Review TeX markup before importing.')
    return re.sub(r'([%&#_$])', r'\\\1', value)


def period(value):
    match = re.fullmatch(r'(\d{4})(?:\.(\d{1,2}))?\s*[-–—]\s*(\d{4})(?:\.(\d{1,2}))?(?:\s*\(\+(\d+)\s*(?:y|years?)\))?', value, re.I)
    if not match:
        raise ValueError(f'Unrecognized project period: {value}')
    y1, m1, y2, m2, extension = match.groups()
    start = date(int(y1), int(m1 or 1), 1)
    end = date(int(y2), int(m2 or 12), 1)
    if start > end:
        raise ValueError(f'Reversed project period: {value}')
    left = MONTHS[start.month-1] if m1 else y1
    if m1 and (y1 != y2 or not m2):
        left += ' ' + y1
    right = (MONTHS[end.month-1] + ' ' if m2 else '') + y2
    suffix = f" (+{extension}~year{'s' if extension != '1' else ''})" if extension else ''
    return start, end, left + '--' + right + suffix


def parse_card(card, today):
    def text(node):
        if not node:
            raise ValueError('Missing project field')
        return ' '.join(node.get_text(' ', strip=True).split())

    name = text(card.select_one('.publication-body h3'))
    badge = text(card.select_one('.pub-badge'))
    if badge not in ('Current', 'Completed'):
        raise ValueError(f'Unexpected project status: {badge}')
    fields = {}
    for label in card.select('.publication-meta > span > b'):
        key = text(label)
        if key in fields:
            raise ValueError(f'Duplicate {key} for {name}')
        fields[key] = text(label.parent).removeprefix(key).strip()
    if not name or not all(fields.get(k) for k in ('Role', 'Period', 'Funding Source', 'Title')):
        raise ValueError(f'Incomplete project: {name}')
    role = fields['Role'].split(' (')[0]
    if role not in ('PI', 'Co-PI', 'Participant'):
        raise ValueError(f'Unknown research role: {role}')
    start, end, dates = period(fields['Period'])
    # The base month is inclusive. Optional years are not confirmed extensions.
    completed = badge == 'Completed' or end < today.replace(day=1)
    program = fields.get('Program', '')
    title = fields['Title']
    if name == 'Industry Project 2026-1 (Confidential)' and not program:
        program = 'Industry-academic technical service'
    if name == 'NRF Early-career Research Program (Type B)':
        title = title.removeprefix('AIMS: ')
    if name == 'InnoCORE':
        title = title.replace('DGIST team on', 'DGIST Team on')
    if name == 'N-HRHR' and title == 'Exploring human-robot collaborative coexistence in the era of large-scale robots':
        title = 'Exploring Human-Robot Collaborative Coexistence in the Era of Large-Scale Robots'
    if name == 'P2P' and title == 'Development of a Lv.4 passenger-van autonomous driving vehicle platform for point-to-point mobility in designated areas':
        title = 'Development of a Level-4 Passenger-Van Autonomous Driving Platform for Point-to-Point Mobility in Designated Areas'
    label = {'Glocal Lab': 'Center', 'Basic Research Laboratory (Exploratory Type)': 'Topic'}.get(name, 'Title')
    values = [escape(NAMES.get(name, name)), role, dates, escape(fields['Funding Source']),
              escape(program), r'\textbf{' + label + ':} ' + escape(title)]
    row = r'\fundrow' + ''.join('{' + field + '}' for field in values)
    return completed, end if completed else start, row


def update(tex, html, today):
    soup = BeautifulSoup(html, 'html.parser')
    cards = soup.select('article.project-card')
    if not cards or len(cards) != len(soup.select('.project-current, .project-completed')):
        raise ValueError('Unexpected APRL project card structure')
    rows = [parse_card(card, today) for card in cards]
    if len(set(row for _, _, row in rows)) != len(rows):
        raise ValueError('Duplicate project rows')
    if len(rows) < tex.count(r'\fundrow{'):
        raise ValueError('Project count decreased. Review removals before syncing.')
    for completed, heading in enumerate(HEADINGS):
        marker = r'\subsection{' + heading + '}\n' + r'\begin{fundedtable}' + '\n'
        if tex.count(marker) != 1:
            raise ValueError(f'Expected one {heading} table')
        start = tex.index(marker) + len(marker)
        end = tex.index(r'\end{fundedtable}', start)
        if any(not line.startswith(r'\fundrow{') for line in tex[start:end].splitlines() if line.strip()):
            raise ValueError(f'Unexpected content in {heading}')
        selected = [row + '\n' for done, _, row in sorted(rows, key=lambda r: r[1], reverse=True) if done == completed]
        tex = tex[:start] + ''.join(selected) + tex[end:]
    return tex


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--as-of', type=date.fromisoformat, default=datetime.now(timezone(timedelta(hours=9))).date())
    args = parser.parse_args()
    source = TEX.read_text(encoding='utf-8')
    result = update(source, args.html.read_text(encoding='utf-8'), args.as_of)
    if result != source:
        if args.check:
            raise SystemExit('Funded projects differ from APRL')
        with TEX.open('w', encoding='utf-8', newline='\n') as output:
            output.write(result)
    print(f"Projects checked for {args.as_of} KST, changed={result != source}")


if __name__ == '__main__':
    main()
