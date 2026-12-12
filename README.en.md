# Crimson Skies Korean & Widescreen Patch

**[Download 1.0 RC1](https://github.com/schultz1138/crimson-skies-korean-wide/releases/tag/v1.0.0-rc.1)** · Windows game **2612.708.1100.0** · [Install and restore](unified/remaster/README.en.md) · [Build](docs/RC1.en.md)

RC1 updates radio and cinematic performances and captions, and addresses a first-load crash at 4K with 4x MSAA. It is an unsigned prerelease. Use the previous installer to restore stock files before upgrading.

An unofficial fan patch for **Crimson Skies: High Road to Revenge**, with Korean captions, AI Korean voices and optional widescreen.
Own the Windows PC game separately and choose the patch matching your installed game build.

| Installed game build | Download | Installation and recovery |
| --- | --- | --- |
| **2612.708.1100.0** | **[1.0 RC1](https://github.com/schultz1138/crimson-skies-korean-wide/releases/tag/v1.0.0-rc.1)** | **[RC1 guide](unified/remaster/README.en.md)** |
| **2611.323.502.0** | **[0.14.1 Beta 1](https://github.com/schultz1138/crimson-skies-korean-wide/releases/tag/v0.14.1-beta.1)** | **[2611 guide](unified/README.2611.en.md)** |
| **2608.3123.1.0** | [0.14.0 Beta 2](https://github.com/schultz1138/crimson-skies-korean-wide/releases/tag/v0.14.0-beta.2) | [2608 guide](unified/README.en.md) |

**Start from stock files for your current game build after an update.** Use restore backups with the game build that created them. Use Xbox Verify and Repair if Check fails. [한국어](README.md)

## First installation

**Read the SAC notice before starting.** This package is unsigned, and Windows Smart App Control (SAC) can block the installer or patched game. Disabling it reduces app-execution protection across the PC; re-enabling it can block the game again. Re-enabling availability depends on the PC and Windows configuration. The installer does not change security settings. Read the [blocking/SAC guidance](unified/README.en.md#smart-app-control-sac) before deciding to install.

1. Choose the download matching your game build above, expand **Assets**, and download the `CrimsonSkies-Unified-VERSION.zip`. GitHub's `Source code` archives are for developers.
2. Confirm the original game runs, then close both the game and its **Play window**.
3. Extract the whole ZIP into a new folder and run `CrimsonSkiesSetup.exe` inside it.
4. **Choose the game folder → choose a voice/caption preset → select optional widescreen → Check → Install selected.**
5. Wait for the completion message, then choose **Open game**. For widescreen, select a **16:9 resolution such as 1920×1080** in the launcher.

Already using a patch? See the guide for your installed game build in the table above. Use Restore in the old installer **before** the game update. If the game has already updated, start from stock files for the current build.

## Which options do I choose?

Choose one voice/caption preset, then turn widescreen on or off separately.

| What you want | Select in the installer |
| --- | --- |
| English voices with Korean captions | **English voices + Korean captions** |
| Korean voices without added dialogue captions | **Korean voices only (no added captions)** |
| Korean voices with matching captions | **Korean voices + matched captions** |
| Widescreen only | **Original voices and captions** + **Widescreen & high resolutions** checked |

Voices only retains built-in movie captions and required Korean menu/fonts. Allow about **14GB extra space** for the full dub. Voices are already generated; no API key is required. You can start directly from supported stock files.

## Install, change options, restore

- [2612 installation, recovery and source build](docs/RC1.en.md)
- [2611 installation, options and recovery](unified/README.2611.en.md)
- [2608 download through first launch](unified/README.en.md)
- [Upgrade from an existing patch](unified/README.en.md#if-you-already-use-a-patch)
- [Change options or restore](unified/README.en.md#change-options-or-restore)
- [Troubleshooting](unified/README.en.md#troubleshooting)

## 2612 compatibility and testing scope

On one PC, we restored Alpha 4 with its own installer, verified stock files and installed RC1 with all features selected. The first launch loaded an existing profile into the tutorial flight without restarting. Rendering was 3840×2160 with 4x MSAA and output was 1920×1080. Long sessions and the full campaign through the ending remain unverified. This live check took place after the included build report. [RC1 test record](docs/verification/1.0.0-rc.1.json)

[Previous 2612 release](https://github.com/schultz1138/crimson-skies-korean-wide/releases/tag/v0.14.2-alpha.1) · [Alpha 1 guide](unified/README.2612.en.md)

### Earlier Beta 1 for 2611

0.14.1 Beta 1 targets **2611.323.502.0**. It adapts the Native/GPU hooks and host identity checks used by radio captions, HUD and resolution presets. See the [2611 verification record](unified/verification-2611-beta1.json) for actual coverage. Full-campaign and final listening review of every dubbed line remain incomplete. **This does not resolve SAC blocking.**

### Earlier Beta 2 for 2608

Beta 2 fixes supported installations being rejected after Xbox **Verify/Repair**. Caption, voice and widescreen content is unchanged from Beta 1. **This update does not resolve SAC blocking.**

First-mission install/play/restore, file hashes and save preservation were checked. Full-campaign playthrough, 4K gameplay and final listening review of all dialogue remain pending; this is a **beta prerelease**. [Beta 2 verification](unified/verification-beta2.json) · [Earlier eight-configuration verification](unified/verification-beta1.json)

## Older versions and developer resources

Use the unified installer above for a first installation. These resources support older installations or development.

- [Older 0.13 dub/caption tools](docs/DUBBING.en.md)
- [0.12 language packs](docs/MULTILINGUAL.en.md) · [Older profile manager](docs/PROFILE_MANAGER.en.md)
- [0.11-specific installation (Korean)](읽어주세요.txt)
- [2612 unified source build](docs/RC1.en.md) · [2608 source build](unified/README.en.md#for-developers-source-builds) · [0.11 reproduction](docs/REPRODUCING.en.md)
- [Archived README](https://github.com/schultz1138/crimson-skies-korean-wide/blob/v0.14.0-beta.2/README.en.md)
- [Contributing](CONTRIBUTING.en.md) · [Packaging/signing status](unified/SIGNING.md)

Installer source is [MIT](LICENSE); fonts/tools retain their [bundled licenses](THIRD-PARTY-NOTICES.txt). Original game files are not included. This is not an official Microsoft/Xbox project. Original game assets, trademarks, voices and video retain their respective owners' rights.
