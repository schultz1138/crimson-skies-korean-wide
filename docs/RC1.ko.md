# 1.0.0-rc.1 빌드와 검증

[English](RC1.en.md) · [사용자용 설치·복구 안내](../unified/remaster/README.md)

이 버전은 Windows x64 게임 **2612.708.1100.0** 전용입니다. 이 소스는 공개판 0.14.2 Alpha 1의 차분 18개를 재사용하고 [변경한 차분 35개](../unified/remaster/patches)를 결합해 새 설치기를 컴파일합니다. 이전 패치를 게임에 미리 설치할 필요가 없습니다. 설치 대상은 원본 게임입니다.

## 설치 ZIP 만들기

Windows x64, CPython 3.12 x64, .NET Framework 4의 C# 컴파일러가 필요합니다. 저장소 루트에서 PowerShell로 실행하세요. 작업 폴더는 소스와 입력 폴더 밖에 새로 만듭니다. 공개 입력의 URL과 SHA-256은 [signing-input.json](../unified/signing-input.json)에 고정했습니다. 빌드 도중 원본 게임과 개인 키를 사용하거나 내려받은 설치기를 실행하지 않습니다.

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

결과 폴더에는 ZIP, SHA256SUMS.txt와 release-report.json이 생성됩니다. 아래 항목은 이번 미서명 후보에서 일치해야 합니다.

- 매니페스트 SHA-256 `45053f5801ca11462d5e9b4d9df90b77defda5464875aeb1a2294e85e80cc101`
- 게임 파일 29개, 보호 대상 4개, 내부 구성 12개, 자산 캐시 항목 72개
- 무전 파일명 각 1,805개, 기존 번역 1,901구간, 더빙 맞춤 1,905구간

컴파일러가 생성하는 ID와 ZIP 시간 정보에 따라 설치기와 ZIP의 해시는 달라질 수 있습니다. 매니페스트와 차분 해시로 게임에 설치할 파일을 비교하세요. 새 빌드의 ZIP은 그 빌드가 생성한 해시와 대조하세요.

## 개인 소장본으로 추가 확인하기

같은 PowerShell 창에서 두 경로를 소유한 2612 원본 Content **복사본**과 Noto Sans CJK KR Bold 2.004 파일로 바꾼 뒤 실행하세요. 글꼴 SHA-256은 `26d0c6748500a0444844280b308f5b62c7ae92ac6c6ac88148e502dd211eb52a`입니다. 디스크 공간이 충분한 곳에 새 작업 경로를 사용하세요. 테스트 결과와 복사본은 비공개로 보관하세요.

~~~powershell
$stock = 'D:\Owned\Stock2612\Content'
$font = 'D:\Dependencies\NotoSansCJKkr-Bold.otf'
Expand-Archive -LiteralPath "$work\release\$name.zip" -DestinationPath "$work\extracted"
$rc = "$work\extracted\$name"
Invoke-CrimsonBuild unified/verify_owned_remaster.py --baseline $base --bundle $rc --stock $stock --font $font --out "$work\proof"
Invoke-CrimsonBuild unified/tests/owned_roundtrip.py --package $rc --stock $stock --out "$work\roundtrip"
~~~

첫 번째 검사는 공개판에 포함된 해시가 고정된 xdelta로 복사본의 데이터를 풀어 실제 차분 결과와 대조합니다. 무전·영상 자막, 글꼴 2개, 4개 자막 DLL과 4K 보정 파일을 재생성합니다. 원본과 12가지 구성에서 캐시 해시도 다시 계산합니다. 두 번째 검사는 배포 설치기의 검사 기능과 격리된 설정·백업 경로로 빌드한 동일 설치 엔진을 사용합니다. 전체 기능부터 설치한 뒤 8가지 선택, 원본 복구 및 별도 데이터 보존을 확인합니다. 게임을 실행하지 않습니다.

## 소스와 검증 범위

- [무전](../unified/remaster/radio.json) 579개와 [영상](../unified/remaster/movies.json) 51편의 124개 위치에 쓰인 녹음 70개를 추적합니다. 실제 음성은 검수된 차분에서 복원합니다. 합성 API를 호출하지 않습니다. 이 자료에는 음성 생성용 원본 세션과 분리된 녹음 트랙이 없습니다.
- [자막 자료](../unified/remaster/captions)에는 무전 문구 변경 442건, 튜토리얼 42개와 영상 발화 281개에 대응하는 320페이지가 있습니다. [2612 테이블 검사](../unified/remaster_tables.py)는 파일명, 시간, 표시 문구를 대조합니다. [4K 보정](../unified/render_budget_2612.py)은 해당 4K·4x MSAA 구성에서 렌더 타깃 한도를 2,048MiB로 조정합니다.
- 과거 버전에 고정된 빌드 도구는 로컬 재구성 결과를 남깁니다. 같은 버전으로 새 ZIP을 발행하지 않습니다. 이전 공개판의 빌드 절차가 필요하면 해당 태그를 사용하세요.
- 미서명 설치 ZIP의 빌드 검증을 마친 뒤 같은 파일로 PC 한 대에 RC1을 설치했습니다. 4K·4x MSAA에서 기존 프로필로 첫 시도에 튜토리얼 비행까지 진입했습니다. ZIP에 담긴 빌드 시점 안내 이후의 결과는 [실제 설치와 첫 로딩 기록](verification/1.0.0-rc.1.json)을 참고하세요. 장시간 플레이, 엔딩과 다른 PC는 확인 전입니다. Windows에서 차단하면 보안 설정을 유지하고 중단하세요.
