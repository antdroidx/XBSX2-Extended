# XBSX2 Extended

An Xbox Series X|S PS2 emulator with NCAA NEXT legacy texture compatibility and
extended-memory support. Built on [XBSX2 2.0.9.2](https://github.com/XboxEmulationHub/XBSX2/releases/tag/v2.0.9.2),
using [JDHalfrack's high-memory fork](https://github.com/JDHalfrack/pcsx2/tree/ncaa-next-highmem-fix)
as the NCAA NEXT compatibility reference.

Development, commits, documentation and the initial port are **AI-assisted**.
This is an independent community fork; report Extended issues here.

## Preview status

Version **0.1.0-preview.2** targets **Xbox Series X|S, x64 AVX2** in Developer Mode.
Physical Xbox gameplay acceptance is pending. A successful build is not a claim
that NCAA NEXT gameplay, dynasty saves, every texture, or a particular frame rate
has been verified. See [testing and acceptance](docs/EXTENDED_TESTING.md).

**Known report:** NEXT 27 can fail at boot with an invalid jump to `0xffffffff`.
Replacement ISO, manual extended RAM and fastmem-off tests did not resolve the
report. Preview 2 adds an expanded error screen and startup logging; it is a
diagnostic update, not a confirmed fix. See [investigation notes](docs/NEXT27_BOOT_REPORT.md).

Download [0.1.0-preview.2](../../releases/tag/v0.1.0-preview.2): the installer ZIP
includes the signed bundle, x64 dependency, setup notes and checksums.
The [complete diagnostic build passed](../../actions/runs/51691330931); see the
[build record](docs/BUILD_RESULTS.md) for validation and limits.

## What changes

- Automatic 128 MB EE RAM and 8 MB IOP RAM for NCAA Football 06 (`SLUS-21214`),
  with a switch to restore manual RAM selection. Other games retain their normal
  memory settings. Existing XBSX2 high-memory recompiler handling is preserved.
- Bounds checking before fastmem faults index RAM code-page tracking, following
  the high-memory fix's safety requirement.
- **Auto / Legacy (JD4029) / Current** texture naming. Auto selects the original
  NCAA texture algorithm for `SLUS-21214`; Current retains XBSX2's naming.
- Legacy replacement colour interpolation correction for Direct3D 12 and 11,
  with matching Vulkan/OpenGL shader handling. Texture pixels, sampled alpha,
  alpha-test values and framebuffer alpha are retained.
- Coherent cached alpha ranges when asynchronous replacement textures arrive.
- Separate app identity, protocol and settings storage; installs alongside stock
  XBSX2. In-game memory-card saves can be copied manually; save states are
  version-specific and are not guaranteed portable.

This is a focused Xbox port. Android GPU drivers, ARM recompilers and the Android
installer frontend are not part of this application.

## Install and configure

1. Enable Xbox Developer Mode. Download the preview bundle and supplied
   dependencies from a successful build or release.
2. In Xbox Device Portal, upload the `.msixbundle`/`.appxbundle` and its x64
   dependencies. In Dev Home, set **XBSX2 Extended** to application type **Game**.
3. Launch the app and configure your own PS2 BIOS, game directories and writable
   save directories. Back up memory cards before copying them from another app.
4. Add your existing NCAA NEXT ISO. **Settings → Advanced → Enhanced Hardware →
   Automatic NCAA NEXT RAM** is enabled by default. Fully restart the game after
   changing memory settings.
5. For the NEXT texture pack, choose your textures directory under **Graphics →
   Texture Replacement → Search Directory**. Its layout must be
   `textures/SLUS-21214/replacements/...`. Enable **Load Textures**, leave the
   method on **Auto**, use asynchronous loading, and leave precaching off.
6. Start with **Direct3D 12**, modest resolution, and hardware mipmapping off
   for legacy NCAA assets. Measure performance on your console before upscaling.

NCAA serial detection cannot distinguish an original game from a patched NEXT
ISO. For original NCAA Football 06, turn automatic RAM off if stock memory is
desired. The explicit manual extended-RAM switch remains available for other
mods. The preview does not create an ISO or download a texture pack.

## Build from source

The `main` branch contains the complete source. Exact upstream references are
recorded in [SOURCE_LOCK.json](SOURCE_LOCK.json). Licenses and upstream credits
are retained; see also [the original XBSX2 README](README.upstream.md).

Use Visual Studio 2026 with the v145 C++ toolset, UWP C++ support and Windows SDK
10.0.26100.0. The workflow builds UWP dependencies, restores NuGet, runs host and
Direct3D shader regressions, builds the AVX2 application and verifies the package.
Its dependency cache can be prepared with the `dependencies_only` dispatch input.

Local prerequisites and commands:

```powershell
# Run from the repository root in a Visual Studio developer shell.
$env:DEBUG = '0'
.github\workflows\scripts\uwp\build-dependencies-uwp.bat
nuget restore PCSX2_qt.sln
python tools/extended/verify.py
python tools/extended/verify_shaders.py
# Supply a private code-signing certificate at build-signing/extended.pfx
# with subject CN=antdroidx.XBSX2Extended, or override signing properties.
msbuild PCSX2_qt.sln /m '/p:Configuration=Release AVX2' /p:Platform=x64 /p:PlatformToolset=v145 /p:WINRT_XBOX=1 /p:WindowsTargetPlatformVersion=10.0.26100.0 /t:restore,build /p:RestorePackagesConfig=true
```

Published builds use a retained signing certificate in an encrypted repository
secret. Private signing keys are never committed or packaged. Keep the same
certificate for update compatibility.

## Credits and license

- PCSX2 contributors — emulator core and modern extended-memory implementation.
- XboxEmulationHub / SternXD and XBSX2 contributors — Xbox UWP port and frontend.
- SirMangler / TheRhysWyrill — original UWP work.
- JDHalfrack — NCAA NEXT legacy texture behavior and extended-memory reference.
- antdroidx and ARMSX2 Extended contributors — compatibility fixes and this port.
- Original XBSX2 asset contributors and third-party authors retain their credits.

GPL-3.0-or-later, with third-party components under their accompanying licenses.
No PS2 BIOS, game image, game audio, or NCAA texture pack is included.
