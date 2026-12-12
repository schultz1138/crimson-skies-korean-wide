# Crimson Skies Korean and widescreen patch 1.0.0-rc.1

[한국어](README.md) · Windows x64 · Game build **2612.708.1100.0** only

This unofficial fan patch requires your own copy of the game. Choose a voice and subtitle preset and independently toggle widescreen. The Korean synthetic voices are included as deltas. No extra audio download or API key is needed.

## Install and restore

1. Save your progress and close the game and Play window. If you installed an earlier version, **restore the original files with that version's installer first**. Keep your backups.
2. Extract the entire ZIP to a new folder. Allow about 14 GB of free space. This candidate is unsigned. Check the ZIP against SHA256SUMS.txt. If Windows blocks it, keep your security settings intact and stop the installation.
3. Open `CrimsonSkiesSetup.exe`, select the installed game's `Content` directory and run Check. If it fails, verify the game version and previous patch state. Never copy backups from another game build over an update.
4. Select your preferred preset. Choose **Korean voices + matched captions** for captions that follow the Korean speech. Apply the patch and check the resolution in the game's graphics settings. Restoring an older patch can reset it.
5. Use the normal Play button and your existing profile. Use this same installer for option changes and restoration. Backups are under `%LOCALAPPDATA%\CrimsonSkiesUnified\Backups`.

## Changes and test coverage

- The remaster covers 579 radio performances and 70 cinematic recordings used at 124 points in 51 movies. It updates radio and movie captions, font coverage and cached assets.
- The radio lookup correction covers 1,805 filenames on build 2612. For the affected 4K and 4x MSAA configuration with widescreen enabled, the render target heap grows from 1,536 to 2,048 MiB to address a profile loading crash. Consider a lower resolution when memory is limited.
- Alpha 4 used the same game file hashes. On one PC, first profile loading succeeded after two installations, including a short flight test. Live RC1 gameplay, long sessions, the full campaign and other hardware still need verification. Several short foreign-language calls were adapted from context.
- When reporting bugs, include the game and patch versions, resolution, AA, mission and whether it was the first launch. Keep saves and crash dumps private.

See `AI-DUB-NOTICE.txt`, `FONT-NOTICE.txt` and `THIRD-PARTY-NOTICES.txt` for voice, font and component notices.
