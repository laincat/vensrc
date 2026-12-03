# VeneraX Windows fixture replay

Run in PowerShell from the candidate worktree. The separate `.regression-x` directory holds the pinned CLI, source/profile cache, raw reports and synthetic databases. Each live invocation creates its own reading directory. Choose only the cases requiring verification. The checkout and installed npm dependencies can be reused for production validation.

```powershell
$fixture = 'reports/mods-client-fixtures/prepare_run.py'
python -B $fixture
$work = (Resolve-Path .regression-x).Path
if (!(Test-Path "$work/cli/.git")) {
    git -c core.autocrlf=false clone https://github.com/Gandum2077/venera-patrol-cli.git "$work/cli"
    git -C "$work/cli" checkout dd6ded39844e56902d3880b1fc1c201a6d1d1fda
}
if (!(Test-Path "$work/cli/node_modules")) { npm --prefix "$work/cli" ci --no-audit --no-fund }
python -B $fixture --live hot_manga wnacg jm jmx
python -B $fixture --live bh3 copy_web_routes copy_manga copy_manga_multi_accounts source_05_1be182
```

The runner verifies source hashes, stages the VeneraX profile, applies the repository CLI patches in a disposable checkout and invokes `check-all`. It restricts calls to anonymous reading stages, stops further transport on a recognized denial, and blocks common account routes locally. A nonzero CLI exit can accompany a complete report with failed stages. Raw reports and traces are private working files. The evidence records the exact live-run patches and hashes. The local account-route guard was added after JMX's background `/favorite` request encountered a 401. [Acceptance results](../VENERAX_ACCEPTANCE.md)

## Native migration and post-exit reopen

Use the retained VeneraX checkout at commit `a4e20b9f14061fd333e89ca31c6458571e7a7e00`, release 2.3.6 DLLs, and Flutter 3.44.3 Windows SDK. The commands assume the replay layout below. `$client` may instead point to a separate disposable VeneraX checkout at that pin. To restore missing assets, the public [source archive](https://github.com/Kyosee/VeneraX/archive/a4e20b9f14061fd333e89ca31c6458571e7a7e00.zip), [Windows release](https://github.com/Kyosee/VeneraX/releases/tag/v2.3.6) and [Flutter SDK](https://storage.googleapis.com/flutter_infra_release/releases/stable/windows/flutter_windows_3.44.3-stable.zip) supply those three inputs. Verify the release ZIP SHA-256 `d8e8b99847d11ce171f72b1e92ddda5fce5bc809e391078b35bdae65f2c6884a` before extraction. Run in a fresh PowerShell session.

```powershell
$fixture = (Resolve-Path reports/mods-client-fixtures/prepare_run.py).Path
python -B $fixture
$work = (Resolve-Path .regression-x).Path
$client = (Get-ChildItem "$work/venerax" -Directory -Filter 'VeneraX*' | Select-Object -First 1).FullName
$flutter = "$work/flutter-3.44.3/flutter/bin/flutter.bat"
$dll = Get-ChildItem "$work/venerax/app" -Recurse -Filter flutter_qjs_plugin.dll
if ((Get-FileHash $dll.FullName).Hash -ne 'f8590ab13072a6139a55d7066233c68a611a8317231d2ebc0042ad07d31b2f41') { throw 'DLL digest mismatch' }
python -B reports/mods-client-fixtures/quickjs_probe.py
$env:MOD_FIXTURE = $work
$env:CI = 'true'
$env:FLUTTER_SUPPRESS_ANALYTICS = 'true'
$run = Join-Path $work ([guid]::NewGuid().ToString())
$env:TEMP = $env:TMP = "$run/tmp"
$env:APPDATA = "$run/roaming"
$env:LOCALAPPDATA = "$run/local"
$env:PUB_CACHE = "$work/pub-venerax"
New-Item -ItemType Directory -Force $env:TEMP,$env:APPDATA,$env:LOCALAPPDATA | Out-Null
$env:PATH = "$($dll.DirectoryName);$env:PATH"
Copy-Item reports/mods-client-fixtures/venerax_test.dart "$client/test/mods_install_test.dart"
Push-Location $client
try {
    & $flutter pub get --enforce-lockfile
    if ($LASTEXITCODE) { throw 'Flutter dependency resolution failed' }
    & $flutter test --no-pub -r expanded test/mods_install_test.dart
    if ($LASTEXITCODE) { throw 'Migration fixture failed' }
} finally { Pop-Location }
$profile = @(Get-ChildItem $env:TEMP -Directory -Filter 'mods-*')
if ($profile.Count -ne 1) { throw 'Expected one synthetic profile from this invocation' }
python -B $fixture --reopen $profile[0].FullName
```

The fixture installs both old scripts, writes page 7 and `Shelf`, exercises single-provider and overlapping catalogs, switches update origin, and checks the replacement bytes and records through production Dart methods. The final Python process reopens both SQLite files read-only and checks the two installed scripts. The test uses the pinned public source URLs and a loopback catalog server. Its result covers synthetic application data and production methods. A native-window relaunch remains unverified.
