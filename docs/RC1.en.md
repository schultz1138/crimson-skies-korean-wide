# Build and verify 1.0.0-rc.1

[한국어](RC1.ko.md) · [Installation and recovery](../unified/remaster/README.en.md)

This candidate supports Windows x64 game build **2612.708.1100.0**. The build reuses 18 deltas from public 0.14.2 Alpha 1 and combines them with [35 updated deltas](../unified/remaster/patches). It compiles a fresh installer. Players install the resulting ZIP on the stock game and can skip installing any older patch.

## Build the installer ZIP

Use Windows x64, CPython 3.12 x64 and the .NET Framework 4 C# compiler. Run PowerShell from the repository root. Use a fresh output directory outside the checkout and the inputs. [signing-input.json](../unified/signing-input.json) pins the public input URL and archive hash. Building works without game files, credentials or running the downloaded installer.

~~~powershell
$ErrorActionPreference = 'Stop'
$work = Join-Path $env:TEMP ("CrimsonSkies-" + [Guid]::NewGuid().ToString('N'))
New-Item -Path $work -ItemType Directory | Out-Null
$cfg = Get-Content unified/signing-input.json -Raw | ConvertFrom-Json
$zip = Join-Path $work 'baseline.zip'
Invoke-WebRequest -Uri $cfg.baselineUrl -OutFile $zip
if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $cfg.baselineSha256) { throw 'Wrong Alpha 1 ZIP' }
Expand-Archive -LiteralPath $zip -DestinationPath "$work\input"
$base = "$work\input\CrimsonSkies-Unified-0.14.2-alpha.1"
$name = 'CrimsonSkies-Unified-1.0.0-rc.1'
$bundle = "$work\prepared\$name"
py -3.12 -m venv "$work\venv"
if ($LASTEXITCODE) { throw 'venv' }
$python = "$work\venv\Scripts\python.exe"
function Invoke-CrimsonBuild {
    & $python @args
    if ($LASTEXITCODE) { throw "Build failed ($LASTEXITCODE)" }
}
Invoke-CrimsonBuild -m pip install --require-hashes -r pipeline/requirements-win-cp312.txt
Invoke-CrimsonBuild -m unittest discover -s unified/tests -p 'test_*.py'
Invoke-CrimsonBuild unified/release.py prepare --bundle $base --out "$work\prepared"
Invoke-CrimsonBuild unified/remaster_tables.py --bundle $bundle
foreach ($case in 'host_metadata','presets','transactions','cache_transactions') {
    Invoke-CrimsonBuild "unified/tests/$case.py" --package $bundle --out "$work\$case"
}
Invoke-CrimsonBuild unified/release.py finalize --bundle $bundle --preparation "$work\prepared\preparation.json" --out "$work\release"
Get-FileHash -LiteralPath "$work\release\$name.zip" -Algorithm SHA256
Get-ChildItem -LiteralPath "$work\release"
~~~

The output includes the ZIP, SHA256SUMS.txt and release-report.json. For this unsigned candidate, check these values.

- Manifest SHA-256 `45053f5801ca11462d5e9b4d9df90b77defda5464875aeb1a2294e85e80cc101`
- 29 game files, four guards, 12 internal configurations and 72 cache entries
- 1,805 audio names per caption table, 1,901 translated segments and 1,905 voice-matched segments

Compiler IDs and ZIP timestamps can change the installer and archive hashes. Use the manifest and delta hashes to compare the target game files. Check each archive against the checksum generated for that build.

## Optional tests with privately owned files

In the same PowerShell window, replace both paths with a **copy** of your unmodified 2612 Content directory and Noto Sans CJK KR Bold 2.004. The font SHA-256 is `26d0c6748500a0444844280b308f5b62c7ae92ac6c6ac88148e502dd211eb52a`. Use a new scratch directory on a drive with adequate free space. Keep test copies and local reports private.

~~~powershell
$stock = 'D:\Owned\Stock2612\Content'
$font = 'D:\Dependencies\NotoSansCJKkr-Bold.otf'
Expand-Archive -LiteralPath "$work\release\$name.zip" -DestinationPath "$work\extracted"
$rc = "$work\extracted\$name"
Invoke-CrimsonBuild unified/verify_owned_remaster.py --baseline $base --bundle $rc --stock $stock --font $font --out "$work\proof"
Invoke-CrimsonBuild unified/tests/owned_roundtrip.py --package $rc --stock $stock --out "$work\roundtrip"
~~~

The first test uses the pinned xdelta from the public baseline on a scratch copy. It rebuilds the radio and cinematic captions, two fonts, four caption DLL variants and the renderer from source and compares them to the decoded targets. It also recalculates cache hashes for stock and all 12 configurations. The second test runs the shipping installer's check mode and a local build of its engine with isolated backup and settings paths. It starts with the full preset, switches across all eight UI combinations, restores stock files, and checks unrelated data. Neither test launches the game.

## Sources and limits

- [Radio catalog](../unified/remaster/radio.json) tracks 579 recordings. The [movie catalog](../unified/remaster/movies.json) tracks 70 takes used in 124 places across 51 movies. Playback audio comes from the reviewed deltas. No speech synthesis request, private production session or separate recording tracks are required or included.
- [Caption data](../unified/remaster/captions) covers 442 radio text changes, 42 tutorial entries and 320 pages for 281 movie utterances. The [2612 table check](../unified/remaster_tables.py) verifies filenames, timing and text. The [4K adjustment](../unified/render_budget_2612.py) sets a 2,048 MiB render target budget for the affected 4K / 4x MSAA configuration.
- Builders pinned to published IDs retain a verified local tree. They do not issue replacement release archives. Use the corresponding tag for historical release instructions.
- The unsigned package was verified at build time. We then installed the published ZIP on one PC. An existing profile reached tutorial flight on the first attempt at 4K with 4x MSAA. The [live test](verification/1.0.0-rc.1.json) supplements the earlier build report in the ZIP. Long sessions, the ending and other PCs remain unverified. If Windows blocks execution, leave protection settings intact and stop.
