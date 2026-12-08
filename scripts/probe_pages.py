"""一次性诊断：抓取指定站点页面，打印结构线索。不执行站点脚本。"""
import re
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

def fetch(url, data=None, headers=None, timeout=25):
    h = {"User-Agent": UA, "Accept": "text/html,application/json,*/*",
         "Accept-Language": "zh-CN,zh;q=0.9"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(3 * 1024 * 1024)
            return r.status, dict(r.headers), body
    except Exception as e:  # noqa: BLE001
        return getattr(e, "code", "ERR"), {}, str(e).encode()

def show(label, url, needles, data=None, headers=None):
    status, hdrs, body = fetch(url, data=data, headers=headers)
    text = body.decode("utf-8", "ignore") if isinstance(body, bytes) else str(body)
    print(f"\n=== {label} {url}\nstatus={status} ctype={hdrs.get('Content-Type')} len={len(text)}")
    for n in needles:
        print(f"  {n!r}: {text.count(n)}")
    for pat in (r"/api/[a-zA-Z0-9/_\-?=&.%]+", r"/_nuxt/[a-zA-Z0-9/_.\-]+",
                r"__NUXT_DATA__", r"\.mjs", r"/ajax/[a-zA-Z0-9/_\-]+"):
        found = sorted(set(re.findall(pat, text)))[:8]
        if found:
            print(f"  pattern {pat}: {found}")
    for n in needles[:3]:
        i = text.find(n)
        if i >= 0:
            print("  snippet:", repr(text[max(0, i - 120):i + 200])[:400])

show("mxs search", "https://www.mxshm.top/search?keyword=" + urllib.parse.quote("火影"),
     ["mh-item", "mh-list", "comic/", "search"])
show("toomics ajax", "https://global.toomics.com/tc/ajax_search",
     ["search-list-items", "webtoon", "sHtml", "search"], data=b"toonData=" + urllib.parse.quote("love").encode(),
     headers={"X-Requested-With": "XMLHttpRequest", "Content-Type": "application/x-www-form-urlencoded",
              "Referer": "https://global.toomics.com/tc"})
show("gamersky list", "https://acg.gamersky.com/manhua/", ["news/", "manhua/", "search", "acg"])
show("gamersky search host", "https://so.gamersky.com/?q=" + urllib.parse.quote("火影"), ["search", "so."])
show("lcmhx root", "https://lcmhx.cc/", ["lcsearch", "__NUXT__", "/api/", "item/"])
show("lcmhx search", "https://lcmhx.cc/lcsearch/" + urllib.parse.quote("火影") + "/", ["lcsearch", "item", "api"])
show("lcmhx nuxt", "https://lcmhx.cc/_nuxt/", ["api", "entry"])
