import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:venera/foundation/app.dart';
import 'package:venera/foundation/appdata.dart';
import 'package:venera/foundation/comic_source/comic_source.dart';
import 'package:venera/foundation/comic_source/source_library.dart';
import 'package:venera/foundation/comic_type.dart';
import 'package:venera/foundation/comic_source_update_tasks.dart';
import 'package:venera/foundation/history.dart';
import 'package:venera/foundation/js_engine.dart';
import 'package:venera/network/images.dart';
import 'package:venera/foundation/cache_manager.dart';

class Paths extends PathProviderPlatform {
  final String path;
  Paths(this.path);
  @override
  Future<String?> getApplicationSupportPath() async => path;
  @override
  Future<String?> getApplicationCachePath() async => path;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test(
    'paired public searches, selected reader and saved history',
    () async {
      HttpOverrides.global = null;
      final dir = Platform.environment['MYHL_RUN']!;
      final catalog = jsonDecode(
        File('$dir/../../../../monitor/catalog.json').readAsStringSync(),
      );
      final sample = catalog['sources'].singleWhere(
        (x) => x['key'] == 'private_myhl' && x['id'] == '9ac3e3a327b55f81a4ad1205c3686cf38fb8da01b11af31f39cbf76abd9ebbb4',
      )['sample'];
      const key = 'private_myhl';
      final saved = sample['comicId'] as String;
      final term = Uri.parse(
        saved,
      ).pathSegments.where((s) => s.isNotEmpty).last.split('ding').first;
      final data = Directory(dir).createTempSync('profile-');
      debugDefaultTargetPlatformOverride = TargetPlatform.windows;
      PathProviderPlatform.instance = Paths(data.path);
      PackageInfo.setMockInitialValues(
        appName: 'VeneraX',
        packageName: 'venera',
        version: '2.3.6',
        buildNumber: '1',
        buildSignature: '',
      );
      await App.init();
      App.isInitialized = false;
      debugDefaultTargetPlatformOverride = null;
      await appdata.init();
      Directory('${data.path}/comic_source').createSync();
      JsEngine.cacheJsInit(File('assets/init.js').readAsBytesSync());
      await JsEngine().init();
      CacheManager();
      final manager = ComicSourceManager();
      final history = HistoryManager();
      await history.init();
      final type = ComicType.fromKey(key);
      history.addHistory(
        History.fromMap({
          'type': type.value,
          'id': saved,
          'time': 10000,
          'ep': 1,
          'page': 7,
          'title': key,
          'subtitle': '',
          'cover': '',
        }),
      );
      final oldLib = ComicSourceLibraryManager.add(
        'extended',
        'https://example.invalid/extended.json',
      );
      final modLib = ComicSourceLibraryManager.add(
        'MOD',
        'https://example.invalid/mods.json',
      );
      final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      addTearDown(() => server.close(force: true));
      final scripts = {'old', 'new', 'mod'};
      server.listen((req) async {
        final name = req.uri.pathSegments.last;
        if (scripts.contains(name))
          req.response.add(await File('$dir/$name.js').readAsBytes());
        await req.response.close();
      });
      for (final role in Platform.environment['MYHL_ROLES']!.split(',')) {
        final script = File('$dir/${role == 'rollback' ? 'old' : role}.js');
        final origin = role == 'mod' ? modLib : oldLib;
        ComicSourceLibraryManager.recordOrigin(key, origin.id);
        final provenance = manager.provenanceFor(key)!;
        provenance.updateLibraryId = origin.id;
        ComicSourceLibraryManager.setProvenance(key, provenance);
        await appdata.saveData();
        final installed = manager.find(key);
        if (installed == null) {
          final parsed = await ComicSourceParser().createAndParse(
            script.readAsStringSync(),
            'private_myhl.js',
          );
          expect(manager.add(parsed), isTrue);
        } else {
          manager.setUpdateUrl(
            key,
            'http://127.0.0.1:${server.port}/${role == 'rollback' ? 'old' : role}',
          );
          await ComicSourceUpdateTaskManager.updateSourceFile(installed);
        }
        final src = manager.find(key)!;
        expect(
          File(src.filePath).readAsStringSync() == script.readAsStringSync(),
          isTrue,
        );
        expect(manager.provenanceFor(key)!.originId, origin.id);
        expect(manager.provenanceFor(key)!.updateLibraryId, origin.id);
        expect(history.find(saved, type)!.page, 7);
        final out = <String, dynamic>{
          'role': role,
          'version': src.version,
          'origin': origin.name,
          'savedPage': 7,
        };
        final explore = await src.explorePages.first.loadPage!(1);
        final category = await src.categoryComicsData!.load(
          '国模套图',
          '/category/rentitaotu/guomo/',
          [],
          1,
        );
        final category2 = await src.categoryComicsData!.load(
          '国模套图',
          '/category/rentitaotu/guomo/',
          [],
          2,
        );
        expect(
          explore.data.isNotEmpty &&
              category.data.isNotEmpty &&
              category2.data.isNotEmpty,
          isTrue,
        );
        expect(category.data.first.id != category2.data.first.id, isTrue);
        out['discovery'] = [
          explore.data.length,
          src.categoryData!.categories.first.categories.length,
          category.data.length,
          category2.data.length,
        ];
        for (final query in {
          'prior': sample['keyword'] as String,
          'title': term,
        }.entries) {
          final timer = Stopwatch()..start();
          final res = await src.searchPageData!.loadPage!(query.value, 1, []);
          final row = <String, dynamic>{
            'ms': timer.elapsedMilliseconds,
            'success': !res.error,
          };
          out[query.key] = row;
          expect(res.error, isFalse);
          row['count'] = res.data.length;
          if (query.key != 'title') {
            expect(res.data.isEmpty, isTrue);
            continue;
          }
          final match = res.data
              .where(
                (c) =>
                    Uri.parse(c.id).pathSegments.join('/') ==
                    Uri.parse(saved).pathSegments.join('/'),
              )
              .toList();
          row['targetCount'] = match.length;
          expect(match.length, 1);
          final id = match.single.id;
          row['exactSavedId'] = id == saved;
          row['selectedHost'] = Uri.parse(id).host;
          row['selectedHistoryPage'] = history.find(id, type)?.page;
          if (role == 'mod') {
            expect(id == saved && history.find(id, type)?.page == 7, isTrue);
            final alternate = Uri.parse(
              saved,
            ).replace(host: 'tk3.myhl005.sbs').toString();
            expect(
              src.linkHandler!.domains.contains('tk3.myhl005.sbs'),
              isTrue,
            );
            expect(src.linkHandler!.linkToId(alternate) == saved, isTrue);
            expect(
              (await src.loadComicPages!(alternate, alternate)).data.length,
              31,
            );
          }
          final detail = await src.loadComicInfo!(id);
          expect(detail.error, isFalse);
          final thumb = await ImageDownloader.loadThumbnail(
            detail.data.cover,
            key,
            id,
          ).last;
          final thumbCodec = await ui.instantiateImageCodec(thumb.imageBytes!);
          final thumbFrame = await thumbCodec.getNextFrame();
          row['thumbnailDecoded'] = thumbFrame.image.width > 0;
          thumbFrame.image.dispose();
          thumbCodec.dispose();
          final ep = detail.data.chapters!.allChapters.keys.single;
          final pages = await src.loadComicPages!(id, ep);
          expect(pages.error, isFalse);
          row['pages'] = pages.data.length;
          final image = await ImageDownloader.loadComicImageUnwrapped(
            pages.data.first,
            key,
            id,
            ep,
          ).last;
          final codec = await ui.instantiateImageCodec(image.imageBytes!);
          final frame = await codec.getNextFrame();
          row['image'] = [
            image.imageBytes!.length,
            frame.image.width,
            frame.image.height,
          ];
          frame.image.dispose();
          codec.dispose();
        }
        final forced = await src.loadComicPages!(saved, sample['epId']);
        expect(forced.error, isFalse);
        out['forcedSavedPages'] = forced.data.length;
        expect(forced.data.length, 31);
        print('MYHL ${jsonEncode(out)}');
      }
    },
    timeout: const Timeout(Duration(minutes: 8)),
  );
}
