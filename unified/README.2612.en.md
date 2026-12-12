# 0.14.2 Alpha 1 — 2612 game compatibility

This guide covers the published Alpha 1. For the new candidate, see [RC1](../docs/RC1.en.md).

Use a stock Windows x64 Crimson Skies installation of build **2612.708.1100.0**. This build reuses the existing Korean translation, dubbing, and captions, with updated in-game caption, HUD, and widescreen code.

Close the game and Play window, extract the entire ZIP, and open `CrimsonSkiesSetup.exe`. Select the installed game Content folder, run Check, and install the desired voice, subtitle, and widescreen options. Use this same installer to restore the pre-install state.

Restore backups are bound to the game build. Start from stock 2612 files. The source build takes an owned 2612 Content directory, an owned stock 2611 Native DLL, the extracted public 0.14.1 Beta 1, and CPython with pefile, Capstone, and Keystone. Run `python unified/build_2612.py --help` for arguments.
