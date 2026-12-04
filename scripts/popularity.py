"""Replay reviewed monthly evidence. Run from the repository root."""
import csv
import json
from pathlib import Path

DATA = Path('data/popularity')
OUTPUT = Path('monitor/popularity.json')


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def classify(rank, visits, bucket):
    signals = [(rank, 100_000, 200_000), (bucket, 100_000, 200_000)]
    high = sum(value is not None and value <= enter for value, enter, _ in signals)
    low = sum(value is not None and value > leave for value, _, leave in signals)
    high += visits is not None and visits >= 1_000_000
    low += visits is not None and visits < 500_000
    if high >= 2:
        return 'high'
    complete = all(value is not None for value in (rank, visits, bucket))
    if complete and low >= 2 and high == 0:
        return 'low'
    if sum(value is not None for value in (rank, visits, bucket)) < 2:
        return 'unknown'
    return 'hold'


def monthly_vote(row):
    # A completed list supplies a lower bound sufficient for threshold comparison.
    rank = row['rank']
    if rank == '>1000000':
        rank = 1_000_001
    elif rank == 'outside PLD scope':
        rank = None
    return classify(int(rank) if rank else None,
                    int(row['visits']) if row['visits'] else None,
                    int(row['cruxBucket']) if row['cruxBucket'] else None)


def decisions(rows):
    states = {}
    previous = {}
    for row in sorted(rows, key=lambda r: (r['month'], r['site'])):
        site = row['site']
        vote = monthly_vote(row)
        year, month = map(int, row['month'].split('-'))
        serial = year * 12 + month
        if previous.get(site) == (serial, vote) and vote in ('low', 'high'):
            states[site] = vote == 'high'
        previous[site] = (serial + 1, vote)
    return states


def main():
    sites = read_csv(DATA / 'sites.csv')
    mapping = {row['key']: row['site'] for row in sites}
    if len(sites) != len(mapping):
        raise ValueError('Duplicate key in site mapping')
    catalog = json.loads(Path('monitor/catalog.json').read_text(encoding='utf-8'))['sources']
    catalog_keys = {s['key'] for s in catalog}
    missing = catalog_keys - mapping.keys()
    if missing:
        raise ValueError(f'Unreviewed keys: {sorted(missing)}')
    rows = read_csv(DATA / 'monthly.csv')
    if len({(r['month'], r['site']) for r in rows}) != len(rows):
        raise ValueError('Duplicate site/month')
    if not rows:
        raise ValueError('Empty popularity history; keep the reviewed membership')
    states = decisions(rows)
    previous_keys = set(json.loads(OUTPUT.read_text(encoding='utf-8'))['mainKeys']) if OUTPUT.exists() else set()
    keys = sorted(key for key in catalog_keys if states.get(mapping[key], key in previous_keys))
    OUTPUT.write_bytes((json.dumps({'schemaVersion': 1, 'mainKeys': keys}, indent=2) + '\n').encode())
    votes = {(r['month'], r['site']): monthly_vote(r) for r in rows}
    months = sorted({r['month'] for r in rows})
    released = {s['key'] for s in json.loads(Path('data/sources.lock.json').read_text(encoding='utf-8'))}
    with (DATA / 'coverage.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['key', 'site', 'released', *months, 'qualified'])
        for key, site in sorted(mapping.items()):
            writer.writerow([key, site, int(key in released),
                             *(votes.get((month, site), 'unmapped' if site == '-' else 'unknown') for month in months),
                             int(key in keys)])


if __name__ == '__main__':
    main()
