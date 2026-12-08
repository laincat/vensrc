/// 爱飒漫画（isamanhua，现跳转看漫画 kanman.com）Vensrc 维护版
///
/// 为什么单独维护：上游 1.0.0 的 search.load 请求 /search/?keywords= 页面，
/// 该页面站点已下线（404）；同站可用的搜索接口是 /api/serachcomic，
/// 上游 LX7kM9 1.1.4 里的备用端点也全部失效。
///
/// 相对原来源 YHQY-Dev/venera-sources 1.0.0：
/// 1. search.load：改调 /api/serachcomic/?product_id=1&productname=kmh&platformname=wap&serachKey=…&topNumber=10，
///    用 comic_id / comic_name / latest_cartoon_topic_name 构造 Comic；
/// 2. 详情、章节、图片逻辑未改动。
/** @type {import('../venera-configs-main/_venera_.js')} */

/**
 * 爱飒漫画（正版）→ 现跳转看漫 kanman.com
 * 列表 /{comicId}/ ；章节 getchapterlist；图片 getchapterinfov2.chapter_img_list
 */
class Isamanhua extends ComicSource {
  name = "爱飒漫画 · Vensrc MOD";
  key = "isamanhua";
  version = "1.0.1";
  minAppVersion = "1.0.0";
  url = "https://github.com/laincat/vensrc/blob/main/sources/isamanhua.js";

  static baseUrl = "https://m.kanman.com";
  static headers = {
    "User-Agent":
      "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
    Accept: "text/html,application/json,*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
  };

  static abs(href) {
    if (!href) return "";
    if (href.startsWith("//")) return "https:" + href;
    if (/^https?:/i.test(href)) return href.replace(/^http:/i, "https:");
    try {
      return new URL(href, Isamanhua.baseUrl + "/").href.replace(/^http:/i, "https:");
    } catch (_) {
      return href;
    }
  }

  static parseList(document) {
    let comics = [];
    let seen = {};
    for (let a of document.querySelectorAll("a[href]")) {
      let href = a.attributes["href"] || "";
      let m = href.match(/^\/(\d+)\/?$/);
      if (!m) continue;
      let id = m[1];
      if (seen[id]) continue;
      let title = (a.attributes["title"] || a.text || "").trim().replace(/\s+/g, " ");
      let img = a.querySelector("img");
      let cover = "";
      if (img) {
        cover = img.attributes["data-src"] || img.attributes["src"] || "";
        if (!title) title = (img.attributes["alt"] || "").trim();
      }
      if (!title || title.length < 2) continue;
      if (/登录|注册|下载|App|书架/i.test(title)) continue;
      seen[id] = true;
      comics.push(
        new Comic({
          id,
          title,
          cover: Isamanhua.abs(cover),
        })
      );
    }
    // fallback: cover images linking via parent
    if (comics.length < 3) {
      for (let img of document.querySelectorAll("img")) {
        let src = img.attributes["data-src"] || img.attributes["src"] || "";
        let m = src.match(/\/mh\/(\d+)\.(?:jpg|png)/i);
        if (!m) continue;
        let id = m[1];
        if (seen[id]) continue;
        let title = (img.attributes["alt"] || "").trim() || id;
        seen[id] = true;
        comics.push(new Comic({ id, title, cover: Isamanhua.abs(src) }));
      }
    }
    return comics;
  }

  explore = [
    {
      title: "爱飒漫画",
      type: "multiPageComicList",
      load: async (page) => {
        page = page || 1;
        let url =
          page <= 1
            ? `${Isamanhua.baseUrl}/`
            : `${Isamanhua.baseUrl}/sort/all.html?page=${page}`;
        let res = await Network.get(url, Isamanhua.headers);
        if (res.status !== 200) throw `Invalid status: ${res.status}`;
        let document = new HtmlDocument(res.body);
        let comics = Isamanhua.parseList(document);
        return { comics, maxPage: comics.length > 0 ? page + 1 : page };
      },
    },
  ];

  search = {
    load: async (keyword, options, page) => {
      // 站点已移除 /search/?keywords= 页面，改用站内搜索接口
      const kw = String(keyword || "").trim();
      if (!kw) return { comics: [], maxPage: 1 };
      const url = `${Isamanhua.baseUrl}/api/serachcomic/?product_id=1&productname=kmh&platformname=wap&serachKey=${encodeURIComponent(kw)}&topNumber=10`;
      let res = await Network.get(url, {
        ...Isamanhua.headers,
        Accept: "application/json,*/*",
        Referer: `${Isamanhua.baseUrl}/`,
      });
      if (res.status !== 200) throw `Invalid status: ${res.status}`;
      let data;
      try {
        data = JSON.parse(res.body);
      } catch (_) {
        throw "搜索接口返回异常";
      }
      let list = (data && data.data) || [];
      if (!Array.isArray(list)) list = [];
      let comics = [];
      let seen = {};
      for (const it of list) {
        let id = String(it.comic_id || it.id || "").replace(/\D/g, "");
        let title = String(it.comic_name || it.name || "").trim();
        if (!id || !title || seen[id]) continue;
        seen[id] = true;
        comics.push(
          new Comic({
            id,
            title,
            cover: `https://image.yqmh.com/mh/${id}_2_1.jpg-400x200.webp`,
            subTitle: String(it.latest_cartoon_topic_name || "").trim(),
          })
        );
      }
      return { comics, maxPage: 1 };
    },
    optionList: [],
  };

  comic = {
    loadInfo: async (id) => {
      id = String(id).replace(/\D/g, "");
      let listRes = await Network.get(
        `${Isamanhua.baseUrl}/api/getchapterlist?comic_id=${id}`,
        {
          ...Isamanhua.headers,
          Accept: "application/json,*/*",
          Referer: `${Isamanhua.baseUrl}/${id}/`,
        }
      );
      if (listRes.status !== 200) throw `Invalid status: ${listRes.status}`;
      let listJson;
      try {
        listJson = JSON.parse(listRes.body);
      } catch (_) {
        throw "Invalid chapter list JSON";
      }
      let list = (listJson && listJson.data) || [];
      if (!Array.isArray(list) || list.length < 1) throw "No chapters";

      // title/cover from page or first chapterinfov2
      let title = id;
      let cover = `https://image.yqmh.com/mh/${id}.jpg`;
      try {
        let pageRes = await Network.get(`${Isamanhua.baseUrl}/${id}/`, Isamanhua.headers);
        if (pageRes.status === 200) {
          let tm = String(pageRes.body).match(
            /property="og:title"\s+content="([^"]+)"/i
          );
          if (tm) title = tm[1].replace(/漫画.*$/, "").trim() || title;
          let cm = String(pageRes.body).match(
            /property="og:image"\s+content="([^"]+)"/i
          );
          if (cm) cover = cm[1];
          let nm = String(pageRes.body).match(/"comic_name"\s*:\s*"([^"]+)"/);
          if (nm) title = nm[1];
        }
      } catch (_) {}

      // order by order_num ascending if present
      let items = list.slice();
      items.sort((a, b) => (a.order_num || 0) - (b.order_num || 0));
      let chapters = new Map();
      for (let ch of items) {
        let cid = String(ch.chapter_newid || ch.chapter_id || "");
        if (!cid) continue;
        let name = String(ch.chapter_name || cid).trim();
        if (ch.is_vip || (ch.price && Number(ch.price) > 0)) {
          name = `[VIP] ${name}`;
        }
        chapters.set(cid, name);
      }
      return new ComicDetails({
        title,
        cover: Isamanhua.abs(cover),
        description: "",
        tags: {},
        chapters,
      });
    },

    loadEp: async (comicId, epId) => {
      comicId = String(comicId).replace(/\D/g, "");
      epId = String(epId);
      let url = `${Isamanhua.baseUrl}/api/getchapterinfov2?comic_id=${comicId}&chapter_newid=${encodeURIComponent(
        epId
      )}`;
      let res = await Network.get(url, {
        ...Isamanhua.headers,
        Accept: "application/json,*/*",
        Referer: `${Isamanhua.baseUrl}/${comicId}/`,
      });
      if (res.status !== 200) throw `Invalid status: ${res.status}`;
      let data;
      try {
        data = JSON.parse(res.body);
      } catch (_) {
        throw "Invalid chapter info JSON";
      }
      let cur = (data && data.data && data.data.current_chapter) || {};
      let images = cur.chapter_img_list || [];
      if (!Array.isArray(images) || images.length < 1) throw "No images";
      images = images
        .map((u) => Isamanhua.abs(String(u || "")))
        .filter((u) => /^https?:\/\//i.test(u));
      if (images.length < 1) throw "No images";
      return { images };
    },

    onImageLoad: (url, comicId, epId) => {
      return {
        headers: {
          Referer: Isamanhua.baseUrl + "/",
          "User-Agent": Isamanhua.headers["User-Agent"],
        },
      };
    },
  };
}
