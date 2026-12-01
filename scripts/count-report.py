#!/usr/bin/env python3
"""count-report.py COUNTERS.tsv FOLDER DATE

COUNTERS.tsv: "file<TAB>downloads so far" for the files of the `countme` release, read on DATE (UTC, just after
midnight). They are added to FOLDER/history.csv and FOLDER/README.md is written again: how many computers used Zohara OS.
How computers are counted: docs/ACTIVE-COUNT.md in zohara-settings."""
import csv, datetime as dt, os, sys

CHANNELS = ('stable', 'beta', 'alpha')


def load(path):
    rows = {}
    if os.path.exists(path):
        with open(path, newline='') as f:
            for r in csv.DictReader(f):
                rows[(r['date'], r['file'])] = int(r['total'])
    return rows


def since(rows, name, start, today):
    """Downloads of `name` between the reading of `start` (or the first one after it) and today's; None when unknown."""
    dates = sorted(d for d, n in rows if n == name and start <= d < today)
    now = rows.get((today, name))
    if now is None or not dates:
        return None
    difference = now - rows[(dates[0], name)]
    # a smaller number means a file was put up again, which sets GitHub's counter back
    return difference if difference >= 0 else None


def report(rows, today):
    day = dt.date.fromisoformat(today)
    yesterday = (day - dt.timedelta(days=1)).isoformat()
    # on a Monday (a first of the month) the week (month) just ended is shown
    week_start = (day - dt.timedelta(days=day.weekday() or 7)).isoformat()
    month_start = ((day - dt.timedelta(days=1)).replace(day=1)).isoformat()
    show = lambda v: '–' if v is None else str(v)
    lines = ['# Computers using Zohara OS', '',
             f'Read on {today} (UTC). Only download counts of fixed files: no data about any computer or person is kept.',
             'How it works: `docs/ACTIVE-COUNT.md` in zohara-settings. Test machines are included.', '',
             f'| Channel | On {yesterday} | Week from {week_start} | Month from {month_start[:7]} | Ever counted |',
             '|---|---|---|---|---|']
    for c in CHANNELS:
        daily = since(rows, f'day-{c}', yesterday, today) if (yesterday, f'day-{c}') in rows else None
        lines.append(f'| {c} | {show(daily)} | {show(since(rows, f"week-{c}", week_start, today))} '
                     f'| {show(since(rows, f"month-{c}", month_start, today))} | {show(rows.get((today, f"first-{c}")))} |')
    lines += ['', 'A dash: there is no earlier reading to compare with yet. If the first reading of a week or month came late, '
              'what was counted before it is missing.', '']
    return '\n'.join(lines)


def main(counters, folder, today):
    dt.date.fromisoformat(today)
    os.makedirs(folder, exist_ok=True)
    history = os.path.join(folder, 'history.csv')
    rows = load(history)
    with open(counters) as f:
        for line in f:
            name, total = line.rstrip('\n').split('\t')
            rows[(today, name)] = int(total)
    with open(history, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['date', 'file', 'total'])
        w.writerows([d, n, v] for (d, n), v in sorted(rows.items()))
    text = report(rows, today)
    with open(os.path.join(folder, 'README.md'), 'w') as f:
        f.write(text)
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:4])
