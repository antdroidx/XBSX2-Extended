# NEXT 27 invalid-jump investigation (AI-assisted)

A tester reported `R5900 Exception: Jump to unaligned address (PC: 0xffffffff)`
when loading NEXT 27. Other PS2 games run. A replacement ISO, explicit manual
extended RAM, and disabling fast memory did not resolve the report. No crash
log, failing ISO checksum, BIOS model, or comparable desktop test is available.

These results do not establish ISO corruption, nor do they establish that the
extended-memory implementation is correct. The previous preview's successful
build and host tests were not gameplay acceptance.

## Diagnostic preview 0.1.0-preview.2

This revision adds evidence collection; **it is not a confirmed crash fix**.

The [full diagnostic UWP build](https://github.com/antdroidx/XBSX2-Extended/actions/runs/51691330931)
passed for source `3081e3ccd462558de7d54de3c6883fdaaaabcae7`.
The downloaded bundle passed independent package inspection. The production
error reporter was exercised locally with both unmapped and unaligned faults,
32/128 MB modes, and fastmem on/off. Run
`python tools/extended/verify_crash_diagnostics.py` from the repository root.
These are host/build checks; the new screen's physical Xbox layout and the
underlying crash remain unverified.

- The invalid-jump screen and log identify the failing compiled block, target,
  active EE/IOP memory sizes, fastmem state, disc serial/CRC, and app version.
- The unmapped-dispatch error explicitly reports an unavailable block address
  as zero; it does not invent an originating instruction address.
- Startup logs record the active memory sizes after memory-mode selection.
- The normal execution path, memory allocation/mapping and ISO reader are
  unchanged. No register dump is claimed: the error path may have cached JIT
  registers that have not been written back to the CPU structure.

## Evidence needed

Install the diagnostic update over the prior preview, cold-boot without a save
state, and capture the complete expanded exception screen. Obtain `emulog.txt`
from the configured logs directory immediately after the failure, plus the BIOS
model and an ISO SHA-256. The disc CRC in the emulator is not the ISO SHA-256.
Use Device Portal's File Explorer to find the Extended app's LocalState data if
the default directories are in use. Do not post BIOS or game images publicly.

If the same ISO is available on a PC, report whether it boots in JDHalfrack's
`ncaa-next-highmem-fix` build. A successful comparison narrows the investigation
but does not prove the Xbox ISO-reading path behaves identically.

## References checked

JDHalfrack's branch head was verified as
`b0a46924377f444300e72d46459a22ef440f695d`, matching SOURCE_LOCK.json. The modern
Xbox core already sizes its EE lookup tables and code-page metadata for exposed
RAM. ARMSX2 Extended's overlay forces extended memory, whereas the Xbox fork
supports serial-based automatic selection and manual selection. Those settings
tests did not resolve this report. No specific root cause has been confirmed.
