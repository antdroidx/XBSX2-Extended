# 0.1.0-preview.1 build record (AI-assisted)

The complete [Xbox UWP build](https://github.com/antdroidx/XBSX2-Extended/actions/runs/51628560736)
passed on 24 December 2026. Exact compiled source:
`e693d97b00ed77d2d5b46d7cce6c5fd964ac91e2`.

## Passed

- Source-built UWP dependencies, NuGet restoration and complete x64 AVX2
  emulator/application compilation with MSVC v145 and Windows SDK 10.0.26100.0.
- Production compatibility-policy and async alpha-update host tests.
- Legacy/current hash preservation and memory/recompiler integration checks.
- Eight production Direct3D pixel shader compilation variants.
- Signing using the retained Extended certificate, subject
  `CN=antdroidx.XBSX2Extended`, thumbprint
  `FD389BE6C3614B820A4F5D343F59243569007303`.
- Package checks: signed bundle, neutral resource packages, one x64 application,
  independent identity, required Xbox capabilities, PE architecture, runtime
  DLLs, GameDB and the Direct3D legacy-opacity shader.
- The downloaded artifact was independently checked against the same package
  gates. The 25,031,336-byte bundle's SHA-256 is
  `e08bc55852aa5694d812a0b4f1f51b9f41dbc4edcf78f0a0aaa2aa12175e94ad`.

## Runtime limits

The optional Windows UWP startup check did not reach launch: Windows refused
deployment with `0x800B0109`, requiring machine-level certificate trust. Machine
trust/security policy was not changed. The temporary user trust entry was removed;
the retained signing certificate and encrypted backup remain for future builds.

No Xbox runtime, high-memory game execution, full-game/dynasty-save, texture-pack
or performance acceptance is claimed. Those checks remain in the
[physical-console acceptance plan](EXTENDED_TESTING.md). Xbox deployment uses
Developer Mode and the Device Portal; the failed Windows deployment is not a
console acceptance result.

The release is a preview. In-game memory-card saves should be backed up before
copying; save-state compatibility across emulator versions is unverified.
