"""一次性诊断：抓取指定站点页面，打印结构线索。不执行站点脚本。"""
import re
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
q = urllib.parse.quote

def fetch(url, data=None, headers=None, timeout=25):
    h = {"User-Agent": UA, "Accept": "text/html,application/json,*/*",
         "Accept-Language": "zh-CN,zh;q=0.9"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read(3 * 1024 * 1024)
    except Exception as e:  # noqa: BLE001
        return getattr(e, "code", "ERR"), {}, str(e).encode()

def show(label, url, needles, data=None, headers=None):
    status, hdrs, body = fetch(url, data=data, headers=headers)
    text = body.decode("utf-8", "ignore") if isinstance(body, bytes) else str(body)
    counts = {n: text.count(n) for n in needles}
    print(f"\n=== {label}\n{url}\nstatus={status} ctype={hdrs.get('Content-Type')} len={len(text)} {counts}")

print("\n########## mxs 关键词探测")
for kw in ["火影", "海贼王", "斗破苍穹", "love", "韩漫"]:
    show(f"mxs {kw}", "https://www.mxshm.top/search?keyword=" + q(kw), ["mh-item", "共找"])

print("\n########## toomics 新搜索入口")
for path in ["/tc/webtoon/search_v2", "/tc/webtoon/search_v2?keyword=love",
             "/tc/webtoon/search_v2?search=love", "/tc/webtoon/search_v2?toonData=love"]:
    show("toomics " + path, "https://global.toomics.com" + path,
         ["search-list-items", "/webtoon/", "love", "Love"])

print("\n########## gamersky 搜索接口")
for u in ["https://so.gamersky.com/api/search?q=" + q("火影"),
          "https://so.gamersky.com/?q=" + q("火影") + "&type=acg",
          "https://acg.gamersky.com/manhua/news/",
          "https://acg.gamersky.com/manhua/list_1.shtml"]:
    show("gamersky", u, ["火影", "manhua/", "list_", "api"])

print("\n########## lcmhx Nuxt 数据来源")
st, hd, body = fetch("https://lcmhx.cc/")
text = body.decode("utf-8", "ignore")
for name in ("qrsearch", "lcsearch"):
    i = text.find(name)
    if i >= 0:
        print(f"\n--- {name} 片段:\n", text[max(0, i - 200):i + 600])
for pat in (r"/_nuxt/[a-zA-Z0-9/_.\-]+\.js", r"window\.__NUXT__[^;]{0,120}"):
    print(pat, sorted(set(re.findall(pat, text)))[:10])
for u in ["https://lcmhx.cc/lcsearch/" + q("火影") + "/-------/",
          "https://lcmhx.cc/lcsearch/-------/1/",
          "https://lcmhx.cc/api/search?q=" + q("火影"),
          "https://lcmhx.cc/_nuxt/"]:
    show("lcmhx", u, ["item", "lcsearch", "api"])
