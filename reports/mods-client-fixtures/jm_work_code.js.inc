    // Mirrors search_page.dart's source-specific work-code suggestion, not search.load.
    const codeId = '1485211', chapter = 'ep_1485211';
    if (!source.comic?.idMatch || !new RegExp(source.comic.idMatch).test(codeId)) return;
    record({event:'workCode.selected', id:codeId});
    const info = await call('comic.loadInfo', () => [codeId]);
    if (!info || observer.denied) return;
    const hasChapter = (map) => entries(map ?? {}).some(([k,v]) =>
      typeof v === 'string' ? k === chapter : v && typeof v === 'object' && hasChapter(v));
    // Pinned ComicDetails does not expose an ID; identity comes from the selected request.
    const selected = hasChapter(info.chapters);
    record({event:'detail', requestedId:codeId, chapterSelected:selected ? chapter : null});
    if (!selected) return;
    const ep = await call('comic.loadEp', () => [codeId,chapter]);
    if (!ep || observer.denied) return;
    const urls = ep.images, n = urls.length;
    record({event:'chapter.list', count:n, sha256:hash(JSON.stringify(urls))});
    for (const pos of new Set([1, Math.ceil(n/2), n])) {
      if (!n || observer.denied) break;
      const url = urls[pos-1];
      record({event:'sample',position:pos,chapterPhotoPath:new URL(url).pathname.startsWith('/media/photos/1485211/')});
      completed.delete('comic.onImageLoad');
      await imageCheck(url,'comic.onImageLoad',[url,codeId,chapter],'image');
      if (results.at(-1)?.status === 'failed') break;
    }
