import 'package:flutter/foundation.dart';
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:venera/foundation/js_engine.dart';
import 'package:venera/foundation/comic_source/comic_source.dart';
import 'package:venera/foundation/comic_source_update_tasks.dart';
import 'package:venera/pages/comic_source_page.dart';
import 'dart:io';
import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:venera/foundation/app.dart';
import 'package:venera/foundation/appdata.dart';
import 'package:venera/foundation/comic_type.dart';
import 'package:venera/foundation/comic_source/source_library.dart';
import 'package:venera/foundation/history.dart';
import 'package:venera/foundation/favorites.dart';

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
  test('old repositories to MOD with history and local bookshelf', () async {
    final fixtures = Directory(Platform.environment['MOD_FIXTURE']!);
    final data = Directory.systemTemp.createTempSync('mods-');
    debugDefaultTargetPlatformOverride = TargetPlatform.windows;
    PathProviderPlatform.instance = FixturePaths(data.path);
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
    final manager = ComicSourceManager();
    final mods = File(
      '${fixtures.parent.path}/subscriptions/mods.json',
    ).readAsStringSync();
    var overlap = false;
    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    server.listen((req) async {
      final name = req.uri.pathSegments.last;
      final dir = overlap && name != 'mods.json'
          ? fixtures.path
          : '${fixtures.parent.path}/subscriptions';
      req.response.headers.contentType = ContentType.json;
      req.response.add(await File('$dir/$name').readAsBytes());
      await req.response.close();
    });
    addTearDown(() => server.close(force: true));
    final base = 'http://127.0.0.1:${server.port}';
    final h = HistoryManager();
    await h.init();
    final f = LocalFavoritesManager();
    await f.init();
    f.createFolder('Shelf');
    final mod = ComicSourceLibraryManager.add('MOD', '$base/mods.json');
    for (final row in jsonDecode(mods)) {
      final key = row['key'] as String;
      final id = key == 'wnacg' ? '397513' : 'huoyingrenzhetedian';
      final channel = key == 'wnacg' ? 'extended' : 'index';
      final oldText = File('${fixtures.path}/$channel.json').readAsStringSync();
      final oldRow = (jsonDecode(oldText) as List).singleWhere(
        (e) => e['key'] == key,
      );
      expect(row['version'], oldRow['version']);
      final oldBytes = File('${fixtures.path}/$key.old.js').readAsStringSync();
      final currentBytes = File(
        '${fixtures.parent.path}/sources/$key.js',
      ).readAsStringSync();
      final type = ComicType.fromKey(key);
      final history = History.fromMap({
        'type': type.value,
        'id': id,
        'time': 10000,
        'ep': 1,
        'page': 7,
        'title': key,
        'subtitle': '',
        'cover': '',
      });
      final favorite = FavoriteItem(
        id: id,
        name: key,
        coverPath: '',
        author: '',
        type: type,
        tags: [],
      );
      final old = ComicSourceLibraryManager.add(channel, '$base/$channel.json');
      final parsed = await ComicSourceParser().createAndParse(
        oldBytes,
        '$key.js',
      );
      expect(manager.add(parsed), isTrue);
      expect(File(parsed.filePath).readAsStringSync(), oldBytes);
      ComicSourceLibraryManager.recordOrigin(key, old.id);
      expect(ComicSourceLibraryManager.provenanceFor(key)!.originId, old.id);
      h.addHistory(history);
      expect(f.addComic('Shelf', favorite), isTrue);
      overlap = false;
      expect(await ComicSourcePage.checkComicSourceUpdate(), 0);
      final single = manager.provenanceFor(key)!;
      expect(single.originId, old.id);
      expect(single.libraryIds, [mod.id]);
      expect(single.updateLibraryId, mod.id);
      expect(manager.updateUrlFor(key), row['url']);
      overlap = true;
      expect(await ComicSourcePage.checkComicSourceUpdate(), 0);
      final prov = ComicSourceLibraryManager.provenanceFor(key)!;
      expect(prov.libraryIds, containsAll([old.id, mod.id]));
      prov.originId = mod.id;
      prov.updateLibraryId = mod.id;
      ComicSourceLibraryManager.setProvenance(key, prov);
      await appdata.saveData();
      manager.setUpdateUrl(key, row['url']);
      ComicSourceUpdateTaskManager.onPurgeLocalData = (source) =>
          purgeSourceLocalData(source, deleteScript: false);
      ComicSourceUpdateTaskManager.pendingDataPurge.add(key);
      await ComicSourceUpdateTaskManager.updateSourceFile(parsed);
      expect(File(parsed.filePath).readAsStringSync(), currentBytes);
      expect(ComicSourceLibraryManager.provenanceFor(key)!.originId, mod.id);
      expect(
        ComicSourceLibraryManager.provenanceFor(key)!.updateLibraryId,
        mod.id,
      );
      expect(h.find(id, type)!.page, 7);
      expect(f.getComic('Shelf', id, type).name, key);
      print('verified $key $channel -> mods, $id page 7 and Shelf');
    }
  });
}
