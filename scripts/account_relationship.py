"""Instrument the reviewed CLI reading path and extract only counts and comparisons."""
import json

METRICS = {'searchCount': 1000000, 'imageWidth': 1000000, 'imageHeight': 1000000,
           'downloadBytes': 20971520}
FLAGS = ('detailFromSearch', 'episodeFromDetail')


def clean_receipt(receipt):
    return {**{name: value if type(value := receipt.get(name)) is int and 0 < value <= limit else 0
               for name, limit in METRICS.items()},
            **{name: receipt.get(name) is True for name in FLAGS}}


def instrument(engine):
    hooks = {
        '  let capabilities = [];': '  const firstSearchIds = new Set();\n  let detailId;\n  let capabilities = [];',
        '        select(comics);': '''        if (["search.load", "search.loadNext"].includes(path) && comics.length) {
          firstSearchIds.add(String(comics[0].id));
          emit({event: "reading.search", stage: path, count: comics.length});
        }
        select(comics);''',
        '      (info) => {\n        context.details = info;\n        context.epId = firstChapter(info.chapters);': '''      (info, args) => {
        context.details = info;
        context.epId = firstChapter(info.chapters);
        detailId = args[0];
        emit({event: "reading.detail", stage, matches: firstSearchIds.has(String(detailId)) &&
          (info.id == null || String(info.id) === String(detailId))});''',
        '      (value) => {\n        context.images = value.images;': '''      (value, args) => {
        context.images = value.images;
        emit({event: "reading.episode", stage, matches: validId(context.epId) &&
          args[0] === detailId && String(args[1]) === String(context.epId), count: context.images.length});''',
        '          assert(r.body?.byteLength > 0, "Image response is empty");': '''          assert(r.body?.byteLength > 0, "Image response is empty");
          if (suffix === "image") emit({event: "reading.download", stage, bytes: r.body.byteLength});''',
        '              return {\n                width: image.width,': '''              if (suffix === "image") emit({event: "reading.decode", stage, width: image.width, height: image.height});
              return {
                width: image.width,''',
    }
    for old, new in hooks.items():
        if engine.count(old) != 1:
            raise ValueError('CLI reading evidence hook changed')
        engine = engine.replace(old, new)
    return engine


def relationship(source, trace_file, authenticated):
    receipt = {}
    login_passed = not authenticated
    stages = {stage['id']: stage for stage in source['stages'] if 'id' in stage}
    event_names = {'search.load': 'reading.search', 'search.loadNext': 'reading.search',
                   'comic.loadInfo': 'reading.detail', 'comic.loadEp': 'reading.episode',
                   'image.download': 'reading.download', 'image.decode': 'reading.decode'}
    observed = {}
    if not trace_file.is_file():
        return clean_receipt(receipt)
    with trace_file.open(encoding='utf-8') as stream:
        for line in stream:
            event = json.loads(line)
            kind, stage = event.get('event'), event.get('stage')
            if kind == 'trace.truncated':
                return clean_receipt({})
            if stage in event_names and kind == event_names[stage]:
                observed[stage] = event
            if event.get('kind') != 'stage.result':
                continue
            result = event.get('result', {})
            actual = stages.get(result.get('id'), {})
            path = result.get('path')
            observation = observed.pop(path, {})
            if actual.get('path') != path or actual.get('status') != 'passed' or result.get('status') != 'passed':
                continue
            if path == 'account.login':
                login_passed = True
            elif path in ('search.load', 'search.loadNext') and login_passed:
                receipt['searchCount'] = observation.get('count')
            elif path == 'comic.loadInfo':
                receipt['detailFromSearch'] = bool(receipt.get('searchCount')) and observation.get('matches') is True
            elif path == 'comic.loadEp':
                receipt['episodeFromDetail'] = (receipt.get('detailFromSearch') is True
                                                and observation.get('matches') is True
                                                and bool(observation.get('count')))
            elif path == 'image.download' and receipt.get('episodeFromDetail') is True:
                receipt['downloadBytes'] = observation.get('bytes')
            elif path == 'image.decode' and receipt.get('downloadBytes'):
                receipt['imageWidth'] = observation.get('width')
                receipt['imageHeight'] = observation.get('height')
    return clean_receipt(receipt)
