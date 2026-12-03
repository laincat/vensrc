import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:venera/foundation/app.dart';
import 'package:venera/foundation/appdata.dart';
import 'package:venera/foundation/comic_source/comic_source.dart';
import 'package:venera/foundation/js_engine.dart';
import 'package:venera/foundation/history.dart';
import 'package:venera/foundation/comic_type.dart';
import 'package:venera/network/images.dart';
import 'package:venera/utils/app_links.dart';

class ReviewPaths extends PathProviderPlatform {
  ReviewPaths(this.root);
  final String root;
  @override
  Future<String?> getApplicationSupportPath() async => root;
  @override
  Future<String?> getApplicationCachePath() async => root;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test(
    'anonymous search, imported detail, public chapter and download',
    () async {
      final env = Platform.environment;
      final build = env['REVIEW_BUILD']!;
      final source = File(env['REVIEW_SCRIPT']!).readAsBytesSync();
      final digest = sha256.convert(source).toString();
      final key = env['REVIEW_KEY']!;
      final mika = key == 'mikagogo';
      expect(['mikagogo', 'toomics'], contains(key));
      final pins = mika
          ? {
              'base':
                  'cb3c96f259cf31e7688aa309866e3e7a43489211c84684d3151d444afb6c51ed',
              'donor':
                  'f7f9d5a98833949f086a342a1e35a69c194ae7cf69afec932e4845c4afaa647d',
              'candidate':
                  'b26ffe254634a3bdfa98cdd3049b439666d2231e87487f68cd2d7d8d7a5c29ea',
            }
          : {
              'base':
                  '3151796678a25b83f3f1e52222f89b2c1d28af85c52f093e9750db013270c5ee',
              'donor':
                  '717c23554644f65a2986b298931779b8cdad21715fd9bd74f7e6f80d36ef2082',
              'candidate':
                  '6bc5b769be711b9007807dfdf6fa1a84b41e3641bfac1f06b74abc30707ac591',
            };
      expect(digest, pins[build]);
      final profile = Directory.systemTemp.createTempSync('mikagogo-review-');
      debugDefaultTargetPlatformOverride = TargetPlatform.windows;
      PathProviderPlatform.instance = ReviewPaths(profile.path);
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
      final proxy = Uri.tryParse(env['HTTPS_PROXY'] ?? '');
      if (proxy != null && proxy.hasPort)
        appdata.settings['proxy'] = '${proxy.host}:${proxy.port}';
      Directory('${profile.path}/comic_source').createSync();
      JsEngine.cacheJsInit(File('assets/init.js').readAsBytesSync());
      await JsEngine().init();
      final manager = ComicSourceManager();
      final id = mika ? '8506' : '8272';
      final ep = mika ? 'gallery' : 'ep_233367_1';
      final type = ComicType.fromKey(key);
      final history = HistoryManager();
      await history.init();
      final original = File(env['REVIEW_BASE']!).readAsBytesSync();
      expect(sha256.convert(original).toString(), pins['base']);
      final old = await ComicSourceParser().createAndParse(
        utf8.decode(original),
        '$key.js',
      );
      expect(manager.add(old), isTrue);
      history.addHistory(
        History.fromMap({
          'type': type.value,
          'id': id,
          'time': 10000,
          'ep': 1,
          'page': 7,
          'title': key,
          'subtitle': '',
          'cover': '',
        }),
      );
      final installed = File(old.filePath);
      await installed.writeAsBytes(source);
      await manager.reload();
      final reader = ComicSource.find(key)!;
      expect(history.find(id, type)!.page, 7);
      String? imported(String url) => resolveAppLink(Uri.parse(url), [
        (sourceKey: reader.key, linkHandler: reader.linkHandler),
      ])?.comicId;
      final workLink = mika
          ? 'https://mikagogo.com/8506/'
          : 'https://global.toomics.com/tc/webtoon/episode/toon/8272';
      final resolved = imported(workLink);
      final chapterLink = mika
          ? null
          : imported(
              'https://global.toomics.com/tc/webtoon/detail/code/233367/ep/1/toon/8272',
            );
      expect(chapterLink, !mika && build == 'candidate' ? id : null);
      expect(resolved, build == 'base' ? null : id);
      final deep = imported(
        '${workLink.replaceFirst(RegExp(r'/$'), '')}/unknown',
      );
      expect(deep, build == 'donor' ? id : null);
      expect(imported('https://example.org/8506/'), isNull);
      final keyword = mika ? '火影' : '甩掉渣男老公';
      final found = (await reader.searchPageData!.loadPage!(
        keyword,
        1,
        [],
      )).data;
      final hit = found.singleWhere((c) => c.id == id);
      final info = (await reader.loadComicInfo!(
        chapterLink ?? resolved ?? hit.id,
      )).data;
      expect(info.title, hit.title);
      final chapters = info.chapters!.allChapters;
      expect(chapters.keys, contains(ep));
      final pages = (await reader.loadComicPages!(hit.id, ep)).data;
      expect(pages, isNotEmpty);
      for (final page in pages) {
        final url = Uri.parse(page);
        expect(url.scheme, 'https');
        expect(
          mika
              ? url.host == 'bu-img.townimg.com'
              : url.host.endsWith('.toomics.com'),
          isTrue,
        );
      }
      final event = await ImageDownloader.loadComicImageUnwrapped(
        pages.first,
        reader.key,
        id,
        ep,
        forDownload: true,
      ).last;
      final bytes = event.imageBytes!;
      final codec = await ui.instantiateImageCodec(bytes);
      final frame = await codec.getNextFrame();
      final dimensions = [frame.image.width, frame.image.height];
      frame.image.dispose();
      codec.dispose();

      final fixture = <String, dynamic>{};
      if (mika) {
        // Preserve the actual first two destinations. Only the first img lacks its src.
        final html =
            '<div class="kz-single-data"><h1>fixture</h1></div><div id="content">'
            '<div class="content_left"><p><a href="${pages[0]}"><img></a></p>'
            '<p><a href="${pages[1]}"><img src="${pages[1]}"></a></p>'
            '<p><a href="https://example.org/other.webp"><img></a></p></div></div>';
        List<dynamic> parsed(String s) => jsonDecode(
          JsEngine().runCode(
                'JSON.stringify(ComicSource.sources.mikagogo.post(${jsonEncode(s)}).images)',
              )
              as String,
        );
        final recovered = parsed(html);
        expect(
          recovered,
          build == 'candidate' ? pages.take(2).toList() : [pages[1]],
        );
        final social = parsed(
          '<meta property="og:image" content="https://example.org/social.webp">'
          '<div class="kz-single-data"><h1>fixture</h1></div><div id="content"><div class="content_left"></div></div>',
        );
        expect(
          social,
          build == 'donor' ? ['https://example.org/social.webp'] : [],
        );
        fixture.addAll({
          'fixtureRecovered': recovered.length,
          'fixtureSocial': social.length,
        });
      }
      await installed.writeAsBytes(original);
      await manager.reload();
      expect(ComicSource.find(key)!.linkHandler, isNull);
      expect(
        sha256.convert(installed.readAsBytesSync()).toString(),
        pins['base'],
      );
      expect(history.find(id, type)!.ep, 1);
      expect(history.find(id, type)!.page, 7);
      File(env['REVIEW_RESULT']!).writeAsStringSync(
        jsonEncode({
          'source': key,
          'keyword': keyword,
          'rollbackHistory': [1, 7],
          'build': build,
          'sha256': digest,
          'utc': DateTime.now().toUtc().toIso8601String(),
          'searchIds': found.map((c) => c.id).toList(),
          'id': hit.id,
          'title': info.title,
          'chapters': chapters,
          'pages': pages.length,
          'orderedHostPathSha256': sha256
              .convert(
                utf8.encode(
                  pages
                      .map((p) {
                        final u = Uri.parse(p);
                        return '${u.host}${u.path}';
                      })
                      .join('\n'),
                ),
              )
              .toString(),
          'manifestSha256': sha256
              .convert(utf8.encode(pages.join('\n')))
              .toString(),
          'firstBytes': bytes.length,
          'firstSha256': sha256.convert(bytes).toString(),
          'dimensions': dimensions,
          'linkId': resolved,
          'unknownPathId': deep,
          'chapterLinkId': chapterLink,
          ...fixture,
        }),
      );
    },
    timeout: const Timeout(Duration(minutes: 3)),
  );
}
