# Changelog

## 1.0.0-rc.1 — 2026-12-13 · Windows build 2612.708.1100.0

- Remaster 579 radio recordings and 70 cinematic takes used at 124 points across 51 movies. Update matched captions, glyph coverage, and the asset cache. The translated and voice-matched caption styles retain separate source tables.
- Correct the 2612 radio caption lookup addresses in both display modes. Recheck the timing and text for all 1,805 audio names in each style.
- Raise the render target budget from 1,536 to 2,048 MiB in the affected 4K / 4x MSAA configuration. Alpha 4 with the same game files passed two first-load attempts on one PC. We then restored Alpha 4, installed RC1 and reached tutorial flight with an existing profile on the first attempt at 4K and 4x MSAA. [RC1 verification](docs/verification/1.0.0-rc.1.json) covers one PC. Longer sessions and the ending remain pending.
- Build the candidate from the pinned 2612 Alpha 1 release and 35 updated deltas. Preserve earlier release IDs. Add offline checks for the remaster and exercise all eight UI combinations with optional owned files.
- [Build and verify](docs/RC1.en.md) · [한국어 안내](docs/RC1.ko.md) · [Installation](unified/remaster/README.en.md)

## 0.14.2-alpha.1 — 2026-12-12

- Add a stock install and source reconstruction path for Windows game build 2612.708.1100.0.
- Reuse the Korean translation, dub and caption assets from 0.14.1 Beta 1. Port the in-game caption, HUD and resolution code and update installer host checks for 2612.
- Verify full-size installation and restoration with all components selected, preserve existing saves, and reach the first tutorial flight with 4K and 4x MSAA configured.
- Track gameplay coverage and remaining checks in the [2612 verification record](unified/verification-2612-alpha1.json).

## 0.14.0-alpha.1 — 2026-11-09

- Add an offline unified setup from exact stock or the public 0.11 foundation
- Select Korean text/fonts, independent widescreen, Korean voices and original/dub/movie-only captions in one screen; enforce dependencies
- Retain the default Alpha2 Native/volume/menu targets, voice-cache refresh and 4K AA support
- Add coherent 29-file fingerprints, selected delta graph, lazy original backups, component switching, atomic replacement and interrupted-operation recovery
- Preserve unrelated settings and save profiles; provide Korean/English installation and source/test guides
- Verify 12 selections with 213 synthetic assertions across 74 operations, plus full-sized installation, component switching and restoration
- Confirm normal gameplay after migrating the maintainer's existing Alpha2 to the unified default complete selection; all 29 game files/4 guards match and the complete settings file is unchanged
- Publish the unified installer and full source archive with bilingual guides and SHA-256 checksums
- Keep pre-existing Alpha2/0.12 restoration, other-combination gameplay checks and full-campaign playthrough limits explicit

## 0.13.0-alpha.2 — 2026-11-09

- Publish the finalized Korean AI dubbing as a separate VCDIFF installer from the public 0.11 foundation: 1,847 dialogue WAVs / 1,943 parts and 56 movies
- Add selectable original-translation and final-spoken-script Korean captions while retaining Korean audio and profile management
- Fix stale movie captions caused by the game's file-size-only ZIP cache; original/dub archives use different supported logical lengths
- Refresh the two changed cinematic dialogue WAVs in an existing English ZIP cache on both install and restore; preserve all other cache bytes with atomic replacement and backups
- Materialize caption span payloads locally from owned game files with six forward/reverse deltas; distribute no raw game-volume or complete-movie payloads
- Publish declarative radio/tutorial/movie captions, fixed Native tables, font/asset reproduction and bilingual installation/build guides
- Verify full-sized audio install/restore/reinstall, public caption bootstrap from both states, style restoration, refusal paths and exact source-rebuilt game hashes
- Keep full-campaign playthrough certification pending; the user confirmed corrected movie captions in actual play

## 0.12.2-alpha.1 — 2026-11-08

- Selected-profile ZIP backups and confirmation-gated deletion; other profiles and shared title data remain intact
- Restore missing profiles from verified backups, with read-only preview, same-account/store binding and no overwrite option
- Recover interrupted delete/restore transactions, including recognized 0.12.1 pending deletes; preserve concurrent provider updates
- Keep the 0.12.0 catalog/receipt identity and existing game/language payloads; package as a separate 0.12.2 launcher bundle
- 512 self-contained Windows/NTFS assertions, separate owned-auxiliary provider round trips and byte-identical repeated launcher/package builds
- Bilingual usage/build guidance and public profile-manager tests; no game files, user saves or Microsoft SDK utilities distributed

## 0.12.0-alpha.1 — 2026-11-07

- Declarative JSON language packs, automatic locale discovery and Korean fallback
- Korean baseline plus explicitly partial English/Spanish contributor examples
- Source-generated glyph coverage, data volumes and read-only native text variants
- Bilingual patch launcher: select/apply a pack, then open the original Play window
- Recoverable four-file switches and selective game-language preference restoration
- Separate add-on for the accepted 0.11 foundation; old releases/build inputs unchanged

## Documentation r2 — 2026-11-07

- English README, source-build and contribution guides with Korean/English navigation
- Other-language subtitle porting guide covering source locations, timing, font coverage and versioned validation
- Illustrative Spanish caption entry; no new runtime locale or language-loader feature
- Same verified pipeline/installer source inputs and accepted beta artifacts

## Source pipeline r1 — 2026-11-07

- 자막·글꼴·Native/GPU/메뉴 및 배포 ZIP의 전체 소스 생성 파이프라인 공개
- Windows CPython3.12 의존성 해시 잠금과 참조 도구 버전 기록
- 게임 파일 5개·차분 6개·설치기·최종 ZIP의 바이트 재현 검증
- 기존 설치용 베타와 릴리즈 태그는 유지

## 0.11.0-beta.1 — 2026-11-07

- 한글 하단 무전·컷신 자막과 재배포 가능한 CS Korean Sans 통합
- 11개 해상도 및 4:3·16:9 자동 전환
- 레이더·로켓 숫자·적 체력바·정지 메뉴 목표 상자 정렬
- 4K AA 선택 유지 및 해당 조건의 보조 버퍼 풀 예산 수정
- 원본/0.10.0-beta.1 설치·설치 전 상태 복구 도구와 소스 공개
- 엔딩까지의 전 장면 플레이 검증과 짧은 외침 4개의 원문 확인은 남아 있음
