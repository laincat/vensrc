import 'package:dio/dio.dart';
import 'package:venera_next/features/comic_source/source_update_service.dart';
import 'package:venera_next/foundation/js_engine.dart';
import 'package:venera_next/features/comic_source/comic_source.dart';
import 'package:venera_next/features/comic_source/js_bridge.dart';
import 'dart:io';
import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:venera_next/foundation/app.dart';
import 'package:venera_next/foundation/appdata.dart';
import 'package:venera_next/foundation/comic_type.dart';
import 'package:venera_next/features/comic_source/source_repositories.dart';
import 'package:venera_next/features/history/history_repository.dart';
import 'package:venera_next/features/history/history_model.dart';
import 'package:venera_next/features/favorites/favorites_repository.dart';
import 'package:venera_next/features/favorites/favorite_models.dart';
import 'package:sqlite3/sqlite3.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('old repositories to MOD with history and local bookshelf', () async {
    final fixtures = Directory(Platform.environment['MOD_FIXTURE']!);
    final data = Directory.systemTemp.createTempSync('mods-');
    App.dataPath = data.path;
    App.version = '1.18.0';
    configureComicSourceJsDataBridge();
    await appdata.init();
    Directory('${data.path}/comic_source').createSync();
    JsEngine.cacheJsInit(File('assets/init.js').readAsBytesSync());
    await JsEngine().init();
    final manager = ComicSourceManager();
    final mods = File(
      '${fixtures.parent.path}/subscriptions/mods.json',
    ).readAsStringSync();
    const base = 'https://github.com/laincat/vensrc/releases/latest/download';
    final h = HistoryRepository(sqlite3.open('${data.path}/history.db'))
      ..initialize();
    final f = FavoritesRepository(sqlite3.open('${data.path}/favorites.db'))
      ..initializeMetadata()
      ..createFolder('Shelf');
    final repos = SourceRepositories.instance;
    final mod = await repos.save(
      name: 'MOD',
      url: '$base/mods.json',
      catalogContents: mods,
    );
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
      final old = await repos.save(
        name: channel,
        url: '$base/$channel.json',
        catalogContents: oldText,
      );
      final oldEntry = SourceRepositories.parseCatalog(
        oldText,
        baseUrl: old.url,
      ).entries.singleWhere((e) => e.key == key);
      final entry = SourceRepositories.parseCatalog(
        mods,
        baseUrl: mod.url,
      ).entries.singleWhere((e) => e.key == key);
      final parsed = await manager.installScript(
        js: oldBytes,
        fileName: '$key.js',
        expectedKey: key,
        origin: SourceOrigin(
          kind: 'repository',
          repositoryId: old.id,
          repositoryName: old.name,
          url: oldEntry.url,
        ),
        beforeInstall: () {},
      );
      expect(File(parsed.filePath).readAsStringSync(), oldBytes);
      expect(repos.originFor(key)!.repositoryId, old.id);
      h.writeProgress(history);
      expect(
        f.addComic('Shelf', favorite, translatedTags: '', append: true),
        isTrue,
      );
      await repos.link(key, mod, entry);
      expect(repos.originFor(key)!.repositoryId, mod.id);
      expect(repos.originFor(key)!.url, entry.url);
      expect(File(parsed.filePath).readAsStringSync(), oldBytes);
      final requested = <String>[];
      final service = SourceUpdateService(
        manager: manager,
        repositories: repos,
        createDio: () {
          final dio = Dio();
          dio.interceptors.add(
            InterceptorsWrapper(
              onRequest: (options, handler) {
                final url = options.uri.toString();
                requested.add(url);
                if (url == mod.url || url == entry.url) {
                  handler.resolve(
                    Response<String>(
                      requestOptions: options,
                      statusCode: 200,
                      data: url == mod.url ? mods : currentBytes,
                    ),
                  );
                } else {
                  handler.reject(
                    DioException(
                      requestOptions: options,
                      error: 'unexpected fixture URL',
                    ),
                  );
                }
              },
            ),
          );
          return dio;
        },
      );
      await service.update(parsed);
      expect(requested, [mod.url, entry.url]);
      final updated = manager.find(key)!;
      expect(File(updated.filePath).readAsStringSync(), currentBytes);
      expect(repos.originFor(key)!.repositoryId, mod.id);
      expect(h.find(id, type.value)!.page, 7);
      expect(f.findComic('Shelf', id, type.value)!.name, key);
      print('verified $key $channel -> mods, $id page 7 and Shelf');
    }
  });
}
