# 3Dii U Builder for Android and Linux

An unofficial, experimental Android port of [3Dii U](https://github.com/J-Glitch2502/3dii-u), a project that recompiles Nintendo 3DS software into Wii U applications.

This port provides an Android and Linux interface for running the build process locally and exporting an installable WUP package.

## Features

- Native Android interface.
- Local conversion on ARM64 devices.
- File selection through the Android document picker.
- Import of 3DS system files and a Wii U OTP.
- WUP output exported as a ZIP archive.
- Built-in tool verification and build logs.
- Bundled Python runtime, devkitPPC and shader tools.

## Current Status

**Experimental preview — development and device testing are ongoing.**

The interface and launcher use Android APIs. The compilation backend currently includes GNU/Linux ARM64 tools and their runtime libraries.

The first preview encountered Android syscall restrictions while starting Python. Preview 2 includes targeted compatibility patches for `set_robust_list` and `clone3`.

Python startup, ordinary threads, subprocess execution and the Builder command have passed ARM64 emulation tests with these patches. Successful execution on physical Android devices and complete game conversion remain unverified.

## Requirements

- An Android device with a 64-bit ARM userspace (`arm64-v8a`).
- Android 8.0 or later as the declared minimum.
- Several gigabytes of free internal storage.
- A supported 3DS input file.
- The required system archives from your 3DS.
- Your Wii U's `otp.bin` to generate WUP output.
- A homebrew-enabled Wii U and a compatible WUP installer.

Actual device compatibility may vary. Android 13 is the current troubleshooting target.

## Supported Input Formats

- `.cia`
- `.3ds`
- `.cci`
- `.cxi`
- `.app`

Encrypted inputs may also require `boot9.bin` and, for some titles, `seeddb.bin`.

## Usage

1. Install the APK and open the application.
2. Select **Test tools**.
3. If verification succeeds, choose your 3DS game file.
4. Select the folder containing your 3DS system files.
5. Select your Wii U's `otp.bin`.
6. Start the WUP build and keep the application open.
7. Save the resulting ZIP archive.
8. Extract its `install` folder onto your Wii U SD card.
9. Install the generated title using your Wii U WUP installer.

The current interface uses French labels.

### 3DS System Files

The import folder can contain:

- `0004009b`
- `000400db`
- `boot9.bin`
- `seeddb.bin`, when required

Readable system archives named by title ID, such as `<title-id>.romfs`, are also supported.

## Known Limitations

- A successful build does not guarantee that the game will run correctly on Wii U.
- Compatibility depends on the upstream recompiler and runtime.
- The Android interface currently exposes the basic WUP workflow.
- External SD data, including the GD3DS Level Pack, requires additional integration.
- Updates, DLC, mods and save imports are not exposed in this preview.
- Large builds may exceed a device's available memory or storage.
- Preview 2 disables kernel registration for GNU robust mutexes. Software depending on robust mutex recovery semantics is unsupported.
- Additional Android compatibility issues may remain.

## Troubleshooting

Run **Test tools** before importing large files.

When reporting an error, include:

- Device model and Android version.
- Preview version.
- The failing tool's name.
- Its exit code.
- The visible build log.

Keep console keys and private files out of public bug reports.

## Credits

- **J-Glitch2502 and the 3Dii U contributors** — upstream Builder and Wii U port.
- **Nathan Soufflet / nathsou** — 3dsrecomp.
- **devkitPro** — devkitPPC, wut and Wii U development tools.
- **Exzap and the Mesa contributors** — CafeGLSL.
- **Project_CTR and pyctr contributors** — 3DS file tooling.
- **Python, GNU, Debian and Android contributors** — runtime and development components.

## Source and Licensing

The upstream 3Dii U project is licensed under EUPL-1.2.

Dependencies retain their respective licenses. See the upstream `LICENSE`, `THIRD_PARTY_LICENSES.md` and the accompanying Android source archive for notices and implementation details.

The application requires users to supply their game files and console-specific data.
