import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:venera/foundation/app.dart';
import 'package:venera/foundation/appdata.dart';
import 'package:venera/foundation/cache_manager.dart';
import 'package:venera/foundation/comic_source/comic_source.dart';
import 'package:venera/foundation/comic_source_update_tasks.dart';
import 'package:venera/foundation/comic_type.dart';
import 'package:venera/foundation/favorites.dart';
import 'package:venera/foundation/history.dart';
import 'package:venera/foundation/js_engine.dart';
import 'package:venera/network/images.dart';

class FixturePaths extends PathProviderPlatform {
  final String path;
  FixturePaths(this.path);
  @override
  Future<String?> getApplicationSupportPath() async => path;
  @override
  Future<String?> getApplicationCachePath() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test(
    'native search, update, history and rollback',
    () async {
      final fixtures = Platform.environment['HACHIRAW_FIXTURE']!;
      final old = File(
        '$fixtures/451400c86bf970a0a85b9d24c2d98ed7915b588f.js',
      ).readAsStringSync();
      final comparison = File(
        '$fixtures/a74dad6fc320dd6dedea7d94f051e3497ebad800.js',
      ).readAsStringSync();
      final candidate = File(
        Platform.environment['HACHIRAW_CANDIDATE']!,
      ).readAsStringSync();
      final data = Directory.systemTemp.createTempSync('hachiraw-');
      debugDefaultTargetPlatformOverride = TargetPlatform.windows;
      PathProviderPlatform.instance = FixturePaths(data.path);
      PackageInfo.setMockInitialValues(
        appName: 'VeneraX',
        packageName: 'venera',
        version: '2.3.6',
        buildNumber: '249',
        buildSignature: '',
      );
      await App.init();
      App.isInitialized = false;
      debugDefaultTargetPlatformOverride = null;
      await appdata.init();
      final proxy = Uri.tryParse(Platform.environment['HTTPS_PROXY'] ?? '');
      final transport =
          proxy != null && proxy.hasAuthority && proxy.userInfo.isEmpty
          ? proxy.authority
          : 'direct';
      appdata.settings['proxy'] = transport;
      Directory('${data.path}/comic_source').createSync();
      JsEngine.cacheJsInit(File('assets/init.js').readAsBytesSync());
      await JsEngine().init();
      final manager = ComicSourceManager();
      const key = 'hachiraw';
      const id = '/manga-diner-raw/';
      const ep = '5119/1474625';
      final type = ComicType.fromKey(key);
      final history = HistoryManager();
      final shelf = LocalFavoritesManager();
      await history.init();
      await shelf.init();
      shelf.createFolder('Shelf');
      var source = await ComicSourceParser().createAndParse(old, '$key.js');
      expect(manager.add(source), isTrue);
      final script = File(source.filePath);
      final baselineSearch = await source.searchPageData!.loadPage!(
        '異世界',
        1,
        [],
      );
      expect(baselineSearch.data, isEmpty);
      final oldDiner = await source.searchPageData!.loadPage!('DINER', 1, []);
      print(
        '1.0.0 local DINER targets ${oldDiner.data.where((row) => row.id == id).length}',
      );
      expect(oldDiner.data.where((row) => row.id == id), isEmpty);
      final oldInfo = (await source.loadComicInfo!(id)).data;
      final oldChapters = oldInfo.chapters!.toJson().keys.toList();
      final epIndex = oldChapters.indexOf(ep) + 1;
      expect(epIndex, greaterThan(0));
      Future<void> decodeChapter(String comic, String chapter) async {
        final pages = (await source.loadComicPages!(comic, chapter)).data;
        final bytes = (await ImageDownloader.loadComicImageUnwrapped(
          pages.first,
          key,
          comic,
          chapter,
        ).last).imageBytes!;
        final codec = await ui.instantiateImageCodec(bytes);
        final image = (await codec.getNextFrame()).image;
        print(
          '${source.version} $comic $chapter ${pages.length} images, ${bytes.length} bytes ${image.width}x${image.height}',
        );
        expect(image.width, greaterThan(1));
        expect(image.height, greaterThan(1));
        image.dispose();
        codec.dispose();
      }

      await decodeChapter(id, ep);
      final latest = (await source.explorePages.single.loadPage!(1)).data.first;
      final recentTarget = (await source.searchPageData!.loadPage!(
        latest.title,
        1,
        [],
      )).data.firstWhere((row) => row.id == latest.id);
      final recentDetail = (await source.loadComicInfo!(recentTarget.id)).data;
      await decodeChapter(
        recentTarget.id,
        recentDetail.chapters!.toJson().keys.first,
      );
      history.addHistory(
        History.fromMap({
          'type': type.value,
          'id': id,
          'time': 10000,
          'ep': epIndex,
          'page': 7,
          'title': 'DINER',
          'subtitle': '',
          'cover': '',
        }),
      );
      expect(
        shelf.addComic(
          'Shelf',
          FavoriteItem(
            id: id,
            name: 'DINER',
            coverPath: '',
            author: '',
            type: type,
            tags: [],
          ),
        ),
        isTrue,
      );
      final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      var offer = candidate;
      server.listen((request) async {
        expect(request.method, 'GET');
        expect(request.uri.path, '/hachiraw.js');
        request.response.write(offer);
        await request.response.close();
      });
      addTearDown(() => server.close(force: true));
      Future<void> replace(String text, String version) async {
        offer = text;
        appdata.settings['proxy'] = 'direct';
        await Future<void>.delayed(const Duration(milliseconds: 1100));
        manager.setUpdateUrl(
          key,
          'http://127.0.0.1:${server.port}/hachiraw.js',
        );
        expect(
          await ComicSourceUpdateTaskManager.updateSourceFile(source),
          version,
        );
        source = ComicSource.find(key)!;
        expect(script.readAsStringSync(), text);
        expect(history.find(id, type)!.page, 7);
        expect(history.find(id, type)!.ep, epIndex);
        expect(shelf.getComic('Shelf', id, type).name, 'DINER');
        appdata.settings['proxy'] = transport;
        await Future<void>.delayed(const Duration(milliseconds: 1100));
      }

      await replace(comparison, '1.1.1');
      expect(
        (await source.searchPageData!.loadPage!('異世界', 1, [])).data,
        isEmpty,
      );
      expect(
        (await source.categoryComicsData!.load('奇幻', '12', [], 2)).data,
        isNotEmpty,
      );
      final comparisonInfo = (await source.loadComicInfo!(id)).data;
      expect(comparisonInfo.chapters!.toJson().keys.toList(), oldChapters);
      await CacheManager().clear();
      await decodeChapter(id, ep);
      await replace(candidate, '1.1.2');
      await CacheManager().clear();
      final search = (await source.searchPageData!.loadPage!(
        'DINER',
        1,
        [],
      )).data;
      final target = search.singleWhere(
        (row) => row.id == id && row.title == 'DINER - RAW',
      );
      final detail = (await source.loadComicInfo!(target.id)).data;
      expect(detail.title, target.title);
      expect(detail.cover, comparisonInfo.cover);
      final cover = (await ImageDownloader.loadThumbnail(
        detail.cover,
        key,
        target.id,
      ).last).imageBytes!;
      final coverCodec = await ui.instantiateImageCodec(cover);
      final thumbnail = (await coverCodec.getNextFrame()).image;
      print(
        'Cover ${cover.length} bytes ${thumbnail.width}x${thumbnail.height}',
      );
      expect(thumbnail.width, greaterThan(1));
      thumbnail.dispose();
      coverCodec.dispose();
      expect(detail.description, isNotEmpty);
      expect(detail.tags['作者'], ['Hirayama Yumeaki']);
      expect(detail.tags['题材'], comparisonInfo.tags['题材']);
      expect(detail.subTitle, comparisonInfo.subTitle);
      expect(detail.chapters!.toJson().keys.toList(), oldChapters);
      final selected = detail.chapters!.toJson().entries.singleWhere(
        (row) => row.value == 'Chapter 267',
      );
      expect(selected.key, ep);
      await decodeChapter(target.id, selected.key);
      final japanese = (await source.searchPageData!.loadPage!(
        '異世界',
        1,
        [],
      )).data;
      expect(japanese, isNotEmpty);
      expect(
        (await source.searchPageData!.loadPage!(
          'vensrcfixtureunmatched39842',
          1,
          [],
        )).data,
        isEmpty,
      );
      expect(source.linkHandler!.linkToId('https://hachiraw.win$id'), id);
      expect(source.idMatcher!.hasMatch(id), isTrue);
      expect(
        (await source.loadComicInfo!('manga-diner-raw')).data.title,
        detail.title,
      );
      final filtered = (await source.searchPageData!.loadPage!(
        latest.title,
        1,
        ['recent'],
      )).data;
      expect(filtered.any((row) => row.id == latest.id), isTrue);
      expect((await source.explorePages.single.loadPage!(2)).data, isNotEmpty);
      expect(
        (await source.categoryComicsData!.load('奇幻', '12', [], 2)).data,
        isNotEmpty,
      );
      print(
        '1.1.2 DINER ${search.length}, 異世界 ${japanese.length}, ${oldChapters.length} chapters in original order, history episode $epIndex page 7',
      );
      // Snapshot the installed bytes at each transition for a post-exit digest check.
      script.copySync('${data.path}/candidate.snapshot');
      await replace(old, '1.0.0');
      final restored = (await source.loadComicInfo!(id)).data;
      expect(restored.chapters!.toJson().keys.elementAt(epIndex - 1), ep);
      expect((await source.loadComicPages!(id, ep)).data, hasLength(20));
      print('Restored original bytes, chapter at saved index, page and Shelf.');
    },
    timeout: const Timeout(Duration(minutes: 6)),
  );
}
