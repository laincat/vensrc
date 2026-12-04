"""Collect two reviewed months to stdout for inspection before appending to history."""
import argparse
import calendar
import concurrent.futures
import csv
import gzip
import hashlib
import io
import html
import json
import re
import sys
import urllib.error
import urllib.request

from popularity import DATA, read_csv


def fetch(url):
    with urllib.request.urlopen(url, timeout=35) as response:
        return response.read()


def rankings(month, sites):
    year, number = map(int, month.split('-'))
    end = f'{month}-{calendar.monthrange(year, number)[1]}'
    meta = json.loads(fetch('https://tranco-list.eu/api/lists/date/' + end))
    raw = fetch(meta['download'])
    lines = raw.decode('ascii').splitlines()
    if len(lines) != 1_000_000 or lines[-1].split(',')[0] != '1000000':
        raise ValueError('Incomplete Tranco list')
    print(month, meta['list_id'], hashlib.sha256(raw).hexdigest(), file=sys.stderr)
    result = dict.fromkeys(sites, '>1000000')
    for rank, domain in csv.reader(lines):
        if domain in result:
            result[domain] = int(rank)
    return meta['list_id'], result


def crux(month, sites):
    revision = 'a67d0c8f09326df09739560bc43205b4f949f8e6'
    url = (f'https://raw.githubusercontent.com/zakird/crux-top-lists/{revision}'
           f'/data/global/{month.replace("-", "")}.csv.gz')
    origins = {prefix + site: site for site in sites for prefix in
               ('https://', 'https://www.', 'http://', 'http://www.')}
    ranks = {}
    with urllib.request.urlopen(url, timeout=60) as stream:
        with io.TextIOWrapper(gzip.GzipFile(fileobj=stream), encoding='utf-8') as text:
            for row in csv.DictReader(text):
                site = origins.get(row['origin'])
                if site:
                    ranks[site] = min(int(row['rank']), ranks.get(site, 10**9))
    return ranks


def traffic(site):
    url = f'https://www.semrush.com/website/{site}/overview/'
    try:
        page = html.unescape(fetch(url).decode())
        if not re.search(r'<title>\s*' + re.escape(site) + r' Website Traffic', page, re.I):
            return {}, 'no domain-specific overview'
        values = re.findall(r'"displayDate":\[0,"(\d{4}-\d\d)-01"\],"visits":\[0,(\d+)\],"desktopVisits"', page)
        return dict(values), 'history' if values else 'no monthly estimates'
    except urllib.error.HTTPError as error:
        return {}, f'HTTP {error.code}'
    except (OSError, UnicodeError) as error:
        return {}, type(error).__name__


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('months', nargs='+')
    args = parser.parse_args()
    mapping = read_csv(DATA / 'sites.csv')
    sites = sorted({r['site'] for r in mapping} - {'-'})
    scoped = {r['site'] for r in mapping if r['scope'] == 'dedicated host'}
    lists = {month: rankings(month, sites) for month in args.months}
    buckets = {month: crux(month, sites) for month in args.months}
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        traffic_by_site = dict(zip(sites, pool.map(traffic, sites)))
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['month', 'site', 'listId', 'rank', 'visits', 'semrushStatus', 'cruxBucket'])
    for month, (list_id, ranks) in lists.items():
        for site in sites:
            values, status = traffic_by_site[site]
            if values and month not in values:
                status = 'month unavailable'
            rank = ranks[site]
            if site in scoped and rank == '>1000000':
                rank = 'outside PLD scope'
            writer.writerow([month, site, list_id, rank, values.get(month), status, buckets[month].get(site)])


if __name__ == '__main__':
    main()
