"""Single BB/JMX work-code pair. Requires prepare_run.WORK/cli at its documented pin."""
import json
import os
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import prepare_run as prep


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Unexpected pinned fixture anchor: ' + old[:80])
    return text.replace(old, new)


LOG = '''import {appendFileSync} from 'node:fs';
const record = obj => appendFileSync(process.env.PAIR_EVENTS, JSON.stringify({at:new Date().toISOString(), ...obj})+'\\n');
'''


def instrument(run):
    path = run / 'src/engine.js'
    text = LOG + path.read_text('utf8')
    lo = text.index('    const credentials = settings.credentials ?? {};')
    hi = text.index('  } finally {', lo)
    text = text[:lo] + Path(__file__).with_name('jm_work_code.js.inc').read_text('utf8') + text[hi:]
    text = replace(text, '  const completed =', '''  const hash = data => createHash('sha256').update(data).digest('hex');
  async function measure(event, bytes) {
    const image = await runtimeImages.decode(bytes);
    record({event, size:bytes.byteLength, sha256:hash(Buffer.from(bytes)), width:image.width, height:image.height,
      rgbaSha256:hash(image.native.pixels)});
  }
  const completed =''')
    text = replace(text, '      const value = await action();', '''      const value = await action();
      if (observer.denied) skip('access_stop', observer.denied);''')
    text = replace(text, '          return r.body;', "          await measure('image.raw',r.body);\n          return r.body;")
    text = replace(text, '              const image = await runtimeImages.decode(bytes);', "              await measure('image.post',bytes);\n              const image = await runtimeImages.decode(bytes);")
    text = replace(text, 'attempt < 2', 'attempt < 1')
    text = replace(text, '      const before = results.length;', '      delete config.onLoadFailed;\n      const before = results.length;')
    path.write_text(text, 'utf8')
    path = run / 'src/observer.js'
    text = LOG + path.read_text('utf8')
    lo = text.index('        if (/\\/(?:favorites?')
    hi = text.index('        const response = await nativeFetch', lo)
    text = text[:lo] + '        guard();\n' + text[hi:]
    text = replace(text, '    const headers =', '''    const stop = (reason, status) => {
      if (!denied) { denied = reason; record({event:'stop', reason, stage, host:new URL(url).hostname,status}); }
      throw new PatrolError('access_stop', denied);
    };
    const guard = () => {
      if (denied) throw new PatrolError('access_stop', denied);
      if (/\\/(?:favorites?|favorite_folder|login|logout|check_?in|daily_check|user|account)(?:[/.]|$)/i.test(new URL(url).pathname))
        stop('restricted_endpoint_blocked_before_send');
    };
    guard();
    const headers =''')
    text = replace(text, '...(options.followRedirects === false ? { redirect: "manual" } : {}),', 'redirect: "manual",')
    text = replace(text, '        const declared =', '''        const host = new URL(url).hostname, status = response.status;
        record({event:'http',stage,host,status,type:response.headers.get('content-type')?.split(';')[0]});
        if ((status >= 300 && status < 400) || [210,401,403,407,429,451].includes(status) || response.headers.get('cf-mitigated')==='challenge') {
          void response.body?.cancel(); stop('http_stop',status);
        }
        const declared =''')
    text = replace(text, 'category === "anti_bot" ||', 'category === "auth_required" || category === "anti_bot" ||')
    text = replace(text, 'denied = `Stopped at ${stage}, HTTP ${response.status} (${category ?? "permission"})`;', "stop(category ?? 'application_denial',response.status);")
    text = replace(text, '      globalThis.fetch = nativeFetch;', '      // Private process exits next; do not remove the transport guard under background tasks.')
    path.write_text(text, 'utf8')
    for name in ['engine', 'observer']:
        subprocess.run(['node', '--check', str(run / f'src/{name}.js')], check=True)


def pair(run, keys, pin, adapter, patches):
    import cloud_audit as audit
    instrument(run)
    catalog = audit.load(prep.ROOT / 'monitor/catalog.json')['sources']
    jobs = []
    for key in keys:
        item, = (i for i in catalog if i['key'] == key and i['version'] == prep.VERSIONS[key])
        root = run / key
        root.mkdir()
        src = prep.WORK / (key + '.js')
        prep.verified(src, item['url'], item['sha256'])
        audit.save(root / 'index.json', [{'key': key, 'fileName': str(src)}])
        audit.save(root / 'config.json', {'version': 1, 'configPaths': [str(root/'index.json')], 'output':str(root/'reports'),
                   'defaults': {**audit.POLICY, 'concurrency':1}, 'sources':{key:{'settings':{'dailyCheckInTask':False}}}})
        env = {k:os.environ[k] for k in ['SystemRoot','PATH','ComSpec'] if k in os.environ}
        env.update({k:str(root) for k in ['TMP','TEMP','USERPROFILE','APPDATA','LOCALAPPDATA']})
        env.update(VENERA_CLIENT_PROFILE='venerax', VENERA_RUNTIME_DATA_DIR=str(root/'runtime'), PAIR_EVENTS=str(root/'events.jsonl'))
        jobs.append((root,env))
    gate = threading.Barrier(2)
    def launch(job):
        root, env = job
        with (root/'cli.log').open('wb') as log:
            gate.wait(timeout=10)
            start = time.time_ns()
            result = subprocess.run([shutil.which('node'), str(run/'bin/venera-patrol.js'),'check-all','--config',str(root/'config.json')],
                                    cwd=root,env=env,stdout=log,stderr=log,timeout=120)
            audit.save(root/'clock.json', {'launchNs':start,'endNs':time.time_ns(),'exit':result.returncode})
    print(run,flush=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(launch, jobs))


if __name__ == '__main__':
    prep.run_cases = pair
    prep.live(['jm','jmx'])
