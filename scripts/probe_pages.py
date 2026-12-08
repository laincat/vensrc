"""一次性诊断：抓取指定站点页面，打印结构线索。不执行站点脚本。"""
import re
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
q = urllib.parse.quote

def fetch(url, headers=None, timeout=25):
    h = {"User-Agent": UA, "Accept": "text/html,application/json,*/*",
         "Accept-Language": "zh-CN,zh;q=0.9"}
    if headers: h.update(headers)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
            return r.status, r.read(3 * 1024 * 1024).decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        return getattr(e, "code", "ERR"), str(e)

print("########## toomics search_v2 结果结构")
st, t = fetch("https://global.toomics.com/tc/webtoon/search_v2?keyword=love")
print("status", st, "len", len(t))
for pat in ["search-item", "item-list", "webtoon-card", "card", "result"]:
    print(f"  {pat}: {t.count(pat)}")
i = t.find("love")
print("  snippet:", repr(t[max(0, i - 300):i + 400])[:700])

print("\n########## lcmhx 脚本与路由")
st, t = fetch("https://lcmhx.cc/")
print("root status", st, "len", len(t))
scripts = re.findall(r'<script[^>]+src="([^"]+)"', t)
print("  scripts:", scripts[:12])
for s in scripts[:12]:
    u = s if s.startswith("http") else "https://lcmhx.cc" + ("" if s.startswith("/") else "/") + s
    st2, js = fetch(u)
    if "qrsearch" in js:
        i = js.find("qrsearch")
        print("  FOUND qrsearch in", u, "status", st2, "len", len(js))
        print("  body:", js[max(0, i - 100):i + 700])
        break
else:
    print("  qrsearch 不在前 12 个外链脚本里")
    i = t.find("qrsearch")
    if i >= 0:
        print("  inline:", t[max(0, i - 200):i + 600])
