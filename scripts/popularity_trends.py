"""Collect worldwide Google web-search interest for site domains against one anchor."""
import argparse
import datetime
import json
import urllib.error
import urllib.parse
import urllib.request

from popularity import DATA, read_csv


def request(endpoint, params):
    url = 'https://trends.google.com/trends/api/' + endpoint + '?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as response:
        text = response.read().decode()
    return json.loads(text[text.index('{'):])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('start', type=datetime.date.fromisoformat)
    parser.add_argument('end', type=datetime.date.fromisoformat)
    parser.add_argument('--terms', nargs='+', help='Explicit domains or brand aliases to compare with the shared anchor')
    args = parser.parse_args()
    anchor = 'mangadex.org'
    sites = {r['site'] for r in read_csv(DATA / 'sites.csv')} - {'-', anchor}
    benchmarks = ['e-hentai.org', 'nhentai.net', 'webtoons.com', 'pixiv.net']
    ordered = ([term for term in dict.fromkeys(args.terms) if term != anchor]
               if args.terms else benchmarks + sorted(sites - set(benchmarks)))
    window = f'{args.start} {args.end}'
    report = dict(anchor=anchor, region='worldwide', window=window, category=0,
                  search='web', queriedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(), batches=[])
    for offset in range(0, len(ordered), 4):
        keywords = [anchor] + ordered[offset:offset + 4]
        batch = {'keywords': keywords}
        report['batches'].append(batch)
        query = dict(comparisonItem=[dict(keyword=k, geo='', time=window) for k in keywords], category=0, property='')
        params = dict(hl='en-US', tz=0, req=json.dumps(query, separators=(',', ':')))
        try:
            widgets = request('explore', params)['widgets']
            widget = next(w for w in widgets if w['id'] == 'TIMESERIES')
            params.update(req=json.dumps(widget['request']), token=widget['token'])
            rows = request('widgetdata/multiline', params)['default']['timelineData']
            batch['series'] = [dict(time=r['time'], value=r['value']) for r in rows if not r.get('isPartial')]
        except (OSError, ValueError, KeyError, StopIteration) as error:
            batch['error'] = str(error)
            report['unrequestedSites'] = len(ordered[offset + 4:])
            break
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
