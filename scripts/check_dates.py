"""Check temporary CV labels against explicit review dates in Korean time."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re

STATUS = re.compile(r'\b(?:accepted|to\s+appear|forthcoming|in\s+press|upcoming|TBA|TBD)\b', re.I)


def check_dates(tex, today):
    errors = []
    for number, line in enumerate(tex.splitlines(), 1):
        text = re.split(r'(?<!\\)%', line, maxsplit=1)[0].strip()
        entry = re.match(r'\\(pub|talkrow)\{([^}]+)\}', text)
        if not entry:
            continue
        # Exclude quoted paper titles and URL paths from the status search.
        detail = re.sub(r'\\href\{[^}]*\}', '', text)
        detail = re.sub(r"``.*?''", '', detail)
        pending = STATUS.search(detail)
        marker = re.search(r'(?<!\\)%\s*review-on:\s*(\d{4}-\d{2}-\d{2})\s*$', line)
        label = f'main.tex:{number} ({entry[2]})'
        if not pending:
            if marker:
                errors.append(f'{label}: remove the unused review date')
            continue
        if not marker:
            errors.append(f'{label}: add % review-on: YYYY-MM-DD for {pending[0]}')
            continue
        try:
            due = date.fromisoformat(marker[1])
        except ValueError:
            errors.append(f'{label}: invalid review date {marker[1]}')
            continue
        if due <= today:
            errors.append(f'{label}: recheck "{pending[0]}" against the official record (due {due})')
    if errors:
        raise ValueError('\n'.join(errors))


def verify_dates():
    today = datetime.now(timezone(timedelta(hours=9))).date()
    check_dates((Path(__file__).resolve().parents[1] / 'main.tex').read_text(encoding='utf-8'), today)
    print(f'Publication and talk status checks passed for {today} KST')


if __name__ == '__main__':
    verify_dates()
