# XBSX2 Extended acceptance record

Development and this record are AI-assisted.

The first preview targets Xbox Series X|S with the x64 AVX2 configuration.
Compilation and host regressions do not establish Xbox gameplay compatibility.

## Automated gates

- Compile and run the production compatibility policies: Auto/Legacy/Current
  hashing, automatic versus manual RAM, every combination of opacity policy
  flags and blend equations, and RAM offsets around 32 MB and 128 MB boundaries.
- Execute the actual SourceMap replacement update body against multiple sources;
  update texture pointers and alpha ranges together while preserving other sources.
- Preserve JDHalfrack's legacy texture-level algorithm and the original modern
  algorithm using independently recorded source fingerprints.
- Check the EE recompiler allocates and maps the exposed RAM size, with metadata
  capacity for 128 MB. Verify the fastmem fault handler checks pointer bounds
  before indexing the code-page metadata array.
- Compile eight actual Direct3D pixel shader variants using the Windows SDK:
  legacy on/off, source/fixed alpha, rasterizer ordered views on/off.
- Build the complete UWP AVX2 application and dependencies from source.
- Inspect the bundled x64 manifest, package signature presence, PE architecture,
  required capabilities, DLLs, GameDB, and shipped Direct3D shader source.
- Reject game images, BIOS ROMs, ELF files, and private signing keys in the package.

## Physical Xbox acceptance — pending

1. Install alongside stock XBSX2 in Developer Mode; confirm distinct save/settings
   storage and correct name. Set the application type to **Game**.
2. Configure BIOS and your existing NEXT 27 ISO. Open a backup of your memory card.
3. Keep **Automatic NCAA NEXT RAM** enabled. Confirm the log reports extended RAM.
4. Reach a game section which executes code above 32 MB; repeat with fastmem on
   and off. Booting only to the title screen is insufficient high-memory coverage.
5. Enable replacement textures, set the method to Auto, and use the legacy NEXT
   pack. Inspect title artwork, uniform numbers, logos and controller graphics.
6. Exercise async loading on/off, cold loading, game close/relaunch, renderer
   reopen, and Legacy/Current mode switches. Check for crashes and stale textures.
7. Play a full game, enter dynasty, simulate, save, close, relaunch, and load the
   memory-card save. Keep original saves backed up. Treat old save states as
   version-specific; they are not migration artifacts.
8. Run another PS2 title with automatic NCAA RAM enabled; confirm stock RAM and
   current texture naming remain active. Then test manual extended RAM separately.

Record console model/OS, package version, game revision, renderer, resolution,
texture settings and the emulator log. No measured FPS or universal correctness
claim is made before physical-device testing.
