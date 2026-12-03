# Windows fixture replay

Run from the candidate vensrc worktree in PowerShell with Python, Git, Node and npm available. The fixtures use a fresh `.regression` directory directly below the worktree. Git must contain the baseline and source objects listed in the report. Extract each source archive under `.regression/<profile>/V*`, each Windows release under `.regression/<profile>/app`, and each corresponding Flutter Windows stable SDK under `.regression/flutter-<version>/flutter`. The report records the binary hashes. Verify those hashes before loading the DLLs. The downloads come from the public tagged Windows releases, GitHub source archives at the indicated commits, and the Flutter stable archive.

```powershell
python -B reports/mods-client-fixtures/prepare_run.py
$work = (Resolve-Path .regression).Path
$fixtures = (Resolve-Path reports/mods-client-fixtures).Path
$profiles = (Get-Content -Raw monitor/clients.json | ConvertFrom-Json).profiles
foreach ($n in 'venerax','venera-next') {
    $p = $profiles.$n
    $dir = Join-Path $work $n
    New-Item -ItemType Directory -Force $dir | Out-Null
    curl.exe -fLsS "https://codeload.github.com/$($p.repository)/zip/$($p.commit)" -o "$dir/source.zip"
    python -m zipfile -e "$dir/source.zip" $dir
    $release = Invoke-RestMethod "https://api.github.com/repos/$($p.repository)/releases/tags/v$($p.version)"
    $asset = $release.assets | Where-Object name -like '*windows.zip'
    curl.exe -fLsS $asset.browser_download_url -o "$dir/windows.zip"
    $hash = (Get-FileHash "$dir/windows.zip").Hash.ToLowerInvariant()
    if ("sha256:$hash" -ne $asset.digest) { throw 'Windows archive digest mismatch' }
    python -m zipfile -e "$dir/windows.zip" "$dir/app"
}
python reports/mods-client-fixtures/quickjs_probe.py
node --test scripts/hot_manga.test.mjs scripts/wnacg.test.mjs
```

For live-site evidence, use a fresh CLI checkout. The preparation script applies the repository patch and profile adapter, checks the source and profile hashes, starts each profile in an empty directory, and passes only system paths and run-local directories to the Node worker. The report preserves the selected stage outputs. Raw CLI reports and traces belong in the disposable directory.

```powershell
git -c core.autocrlf=false clone https://github.com/Gandum2077/venera-patrol-cli.git .regression/cli
git -C .regression/cli checkout dd6ded39844e56902d3880b1fc1c201a6d1d1fda
Push-Location .regression/cli
npm ci --no-audit --no-fund --cache ../npm-cache
Pop-Location
python -B reports/mods-client-fixtures/prepare_run.py --live
```

For production Dart methods, replay each retained fixture in its matching client. The tests set the application paths explicitly and use the release DLLs from the process search path. The VeneraX update task needs access to the two pinned public source URLs. The Next update service receives exact catalog and script bytes through a Dio fixture. Its public dependency forks moved to `venera-app`; the process-local Git rewrite retains the commits in `pubspec.lock`.

```powershell
$env:MOD_FIXTURE = $work
$env:CI = 'true'
$env:FLUTTER_SUPPRESS_ANALYTICS = 'true'
$env:TEMP = $env:TMP = "$work/tmp"
$env:APPDATA = "$work/roaming"
$env:LOCALAPPDATA = "$work/local"
New-Item -ItemType Directory -Force $env:TEMP,$env:APPDATA,$env:LOCALAPPDATA | Out-Null
$env:GIT_CONFIG_COUNT = '2'
$env:GIT_CONFIG_KEY_0 = 'core.longpaths'
$env:GIT_CONFIG_VALUE_0 = 'true'
$env:GIT_CONFIG_KEY_1 = 'url.https://github.com/venera-app/.insteadOf'
$env:GIT_CONFIG_VALUE_1 = 'https://github.com/CyrilPeng/'
$initialPath = $env:PATH
foreach ($n in 'venerax','venera-next') {
    $v = if ($n -eq 'venerax') { '3.44.3' } else { '3.41.4' }
    $sdk = "$work/flutter-$v"
    curl.exe -fLsS "https://storage.googleapis.com/flutter_infra_release/releases/stable/windows/flutter_windows_$v-stable.zip" -o "$sdk.zip"
    python -m zipfile -e "$sdk.zip" $sdk
    $flutter = "$sdk/flutter/bin/flutter.bat"
    $env:PUB_CACHE = "$work/pub-$n"
    $dll = Get-ChildItem "$work/$n/app" -Recurse -Filter flutter_qjs_plugin.dll
    $env:PATH = "$($dll.DirectoryName);$initialPath"
    $client = Get-ChildItem "$work/$n" -Directory -Filter 'V*' | Select-Object -First 1
    Copy-Item "$fixtures/$($n.Replace('-','_'))_test.dart" "$($client.FullName)/test/mods_install_test.dart"
    Push-Location $client.FullName
    & $flutter pub get --enforce-lockfile
    & $flutter test --no-pub -r expanded test/mods_install_test.dart
    if ($n -eq 'venerax') { & $flutter test --no-pub -r expanded test/source_library_test.dart }
    else { & $flutter test --no-pub -r expanded test/features/comic_source/source_repositories_test.dart test/features/comic_source/comic_source_page_test.dart }
    Pop-Location
}
```

Both fixture files report a verified line per source, followed by `All tests passed!`. The Flutter process uses temporary synthetic profiles. For a separate post-exit check, read only the fixture directories it created under `.regression/tmp/mods-*`. Check `appdata.json` → `settings.comicSourceOrigins`, hash `comic_source/*.js`, and query `SELECT id,type,page FROM history ORDER BY id` plus `SELECT id,type,name FROM Shelf ORDER BY id`. VeneraX uses `history.db` and `local_favorite.db`; the Next fixture uses `history.db` and `favorites.db`. The report records the expected values.
