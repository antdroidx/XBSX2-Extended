from pathlib import Path
import sys
import os

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'tools/extended'))
from verify import function, compile_and_run

text = (root / 'pcsx2/x86/ix86-32/iR5900.cpp').read_text()
signature = 'static void recError(u32 error, u32 compiled_block)\n{'
body = function(text, signature)
harness = r'''
#define FMT_HEADER_ONLY
#include "3rdparty/fmt/include/fmt/format.h"
#include <cassert>
#include <string>
using u32 = unsigned int;
struct { u32 pc; } cpuRegs;
namespace Ps2MemSize { u32 ExposedRam = 128u << 20; u32 ExposedIopRam = 8u << 20; }
namespace BuildVersion { const char* AppVersion = "0.1.0-preview.2"; }
bool fastmem = false, paused = false, reported = false;
#define CHECK_FASTMEM fastmem
std::string logged, displayed;
struct ConsoleMock { void Error(const char*, const char* msg) { logged = msg; } } Console;
namespace VMManager {
 std::string GetDiscSerial() { return "SLUS-21214"; }
 u32 GetDiscCRC() { return 0x12345678; }
 void SetPaused(bool value) { assert(reported); paused = value; }
}
namespace Host {
 void ReportErrorAsync(const char* title, const std::string& message) {
   assert(std::string(title) == "R5900 Exception");
   assert(logged == message);
   displayed = message; reported = true;
 }
}
struct Exit {};
void recExitExecution() { assert(paused); throw Exit{}; }
// BODY
int main() {
 cpuRegs.pc = 0xffffffff;
 try { recError(1, 0x04001230); assert(false); } catch(const Exit&) {}
 assert(displayed.find("Jump to unaligned address (PC: 0xffffffff)") != std::string::npos);
 assert(displayed.find("Compiled block: 0x04001230") != std::string::npos);
 assert(displayed.find("EE RAM: 128 MB / IOP RAM: 8 MB") != std::string::npos);
 assert(displayed.find("Fast memory: Off") != std::string::npos);
 assert(displayed.find("SLUS-21214 / CRC: 12345678") != std::string::npos);
 assert(displayed.find("0.1.0-preview.2") != std::string::npos);
 fastmem = true; paused = reported = false;
 Ps2MemSize::ExposedRam = 32u << 20; Ps2MemSize::ExposedIopRam = 2u << 20;
 try { recError(0, 0); assert(false); } catch(const Exit&) {}
 assert(displayed.find("Jump to unmapped recLUT page") != std::string::npos);
 assert(displayed.find("Compiled block: 0x00000000 (0 = unavailable)") != std::string::npos);
 assert(displayed.find("EE RAM: 32 MB / IOP RAM: 2 MB") != std::string::npos);
 assert(displayed.find("Fast memory: On") != std::string::npos);
}
'''.replace('// BODY', body)
os.environ['CL'] = '/utf-8'
compile_and_run(harness)
print('PASS: production error reporter logs/displays source block, actual memory modes and disc metadata before pausing and exiting')
