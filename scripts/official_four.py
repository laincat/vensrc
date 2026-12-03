"""Validate the four approved upstream originals and the live-evidence admission criteria."""
import hashlib
import json

OFFICIAL = 'venera-app/venera-configs'
PIN = 'a04e05591f7832f7166d6660546613c114d6738a'
ROOT = f'https://raw.githubusercontent.com/{OFFICIAL}/{PIN}'
# Sorted per-channel order of the additions. Existing entries are not reserialized individually.
SPECS = {
    'hitomi': ('index.json','hitomi.js','1.1.2','1.4.6','af174079e017718268c1e55b4c955228aab80e97813fe5da15798050840c5d92'),
    'jcomic': ('index.json','jcomic.js','1.0.0','1.4.6','afd7dc75ac1216eec39350ca7a7228d836183b9ec61751f3064dcc53a97422b1'),
    'Komiic': ('extended.json','komiic.js','1.0.3','1.0.0','a467325b6be833afc676099e66563a9af849641ef9e548d1f2304cd2d883d1e8'),
    'goda': ('extended.json','goda.js','1.2.1','1.4.0','dc94b8d5074e342633b2f1c4ca74e9d7cfa3a6952890ab9a56f5c675a1a16fc5'),
}


def checked(ok, message):
    if not ok:
        raise ValueError(message)


def approved_rows(fetch, evidence):
    from cloud_audit import declared_fields
    index = fetch(ROOT+'/index.json')
    checked(hashlib.sha256(index).hexdigest() == '04f85e10db259bffe4384adaad05f17e576546667df31152e65ae915d4ea33ab', 'Upstream index hash differs')
    rows = json.loads(index); by_key={r['key']:r for r in rows}
    checked(len(by_key) == len(rows) == 33 and set(evidence)==set(SPECS), 'Wrong upstream index or audit set')
    additions={'index.json':[], 'extended.json':[], 'mods.json':[]}
    for key,(asset,filename,version,minimum,sha) in SPECS.items():
        official=by_key[key]; url=ROOT+'/'+filename
        checked((official['fileName'],official['version'])==(filename,version), key+' metadata mismatch')
        raw=fetch(url);checked(hashlib.sha256(raw).hexdigest()==sha,key+' upstream bytes differ')
        fields=declared_fields(raw.decode('utf-8-sig'))
        checked((fields['key'],fields['name'],fields['version'],fields['minAppVersion'])==(key,official['name'],version,minimum),key+' script declaration differs')
        e=evidence[key]; stages={s['name']:s for s in e['stages']}
        checked(e['key']==key and e['pin']==PIN and e['sourceSHA256']==sha and e['version']==version and e['anonymous'] and e['client']['name']=='venerax',key+' run identity differs')
        book=e['comicSelection'];ep=e['episodeSelection'];checked(book['origin']=='search returned' and book['id'] and ep['origin'] in ('detail returned','single chapter default'),key+' was not a search-returned work')
        for stage in ('source.load','search.load','comic.loadInfo','comic.loadEp','image.fetch','image.decode'):
            checked(stages[stage]['status']=='returned',key+': '+stage+' failed')
        checked(stages['comic.loadInfo']['args']==[book['id']] and stages['comic.loadEp']['args']==[book['id'],ep['id']],key+' sample identity differs')
        checked(stages['search.load']['count']>0 and stages['comic.loadEp']['count']>0 and stages['image.fetch']['bytes']>0 and min(stages['image.decode'][k] for k in ('bytes','width','height'))>0,key+' empty body or decode')
        additions[asset].append({**official,'url':url,'minAppVersion':minimum,'description':'引用源：'+OFFICIAL})
    return additions
