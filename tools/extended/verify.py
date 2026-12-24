"""Run focused production-policy tests and verify the two texture algorithms."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


def function(text, signature):
    start = text.index(signature)
    brace = text.index('{', start)
    depth = 0
    for end in range(brace, len(text)):
        depth += (text[end] == '{') - (text[end] == '}')
        if depth == 0:
            return text[start:end + 1]
    raise AssertionError(signature)


def fingerprint(text):
    text = re.sub(r'/\*.*?\*/|//[^\n]*', '', text, flags=re.S)
    return hashlib.sha256(re.sub(r'\s+', '', text).encode()).hexdigest()


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def compile_and_run(source):
    with tempfile.TemporaryDirectory(prefix='xbsx2-extended-test-') as directory:
        tmp = Path(directory)
        cpp, exe = tmp / 'regression.cpp', tmp / 'regression.exe'
        cpp.write_text(source, encoding='utf-8')
        if os.name == 'nt':
            compiler = shutil.which('cl')
            args = ['cl', '/nologo', '/EHsc', '/std:c++20', '/W4', '/WX', f'/I{ROOT}', str(cpp), f'/Fe:{exe}', f'/Fo:{tmp}/']
            if compiler:
                subprocess.run(args, check=True, cwd=tmp)
            else:
                vswhere = Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)')) / 'Microsoft Visual Studio/Installer/vswhere.exe'
                install = subprocess.check_output([str(vswhere), '-latest', '-property', 'installationPath'], text=True).strip()
                vcvars = Path(install) / 'VC/Auxiliary/Build/vcvars64.bat'
                script = tmp / 'compile.cmd'
                script.write_text('@echo off\ncall "' + str(vcvars) + '" >nul\nif errorlevel 1 exit /b 1\n' + subprocess.list2cmdline(args) + '\nexit /b %errorlevel%\n')
                subprocess.run(['cmd', '/d', '/c', str(script)], check=True, cwd=tmp)
        else:
            subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', str(ROOT), str(cpp), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True, timeout=20)


def main():
    reference = json.loads(read('tools/extended/hash_reference.json'))
    tc = read('pcsx2/GS/Renderers/HW/GSTextureCache.cpp')
    legacy = function(tc, 'static void HashTextureLevelLegacy(').split('{', 1)[1]
    current = function(tc, 'static void HashTextureLevel(')
    assert fingerprint(legacy) == reference['legacy_hash_body_sha256'], 'JD legacy hash body changed'
    assert fingerprint(current) == reference['current_hash_function_sha256'], 'Current hashing changed'
    key = function(tc, 'GSTextureCache::HashCacheKey GSTextureCache::HashCacheKey::Create(')
    assert 'HashTextureLevelLegacy(TEX0, TEXA' in key and 'HashTextureLevelLegacy(MIP_TEX0, TEXA' in key
    assert '0x00000007FFF00000ULL' in key and '0x00000003FFF00000ULL' in key
    assert 'ret.region_width = legacy ? 0' in key and 'ret.region_height = legacy ? 0' in key
    tr = read('pcsx2/GS/Renderers/HW/GSTextureReplacements.cpp')
    assert 'UsesLegacyTextureHashing() ? hash.TEX0.TCC : 0' in tr
    assert 'UsesLegacyTextureHashing() ? tn.TEX0_TCC : 0' in tr
    changed = function(tr, 'void GSTextureReplacements::GameChanged(')
    assert changed.index('SyncWorkerThread();') < changed.index('s_current_serial = std::move')
    assert 'RemoveAll(true, false, true)' in changed
    config = read('pcsx2/Pcsx2Config.cpp')
    assert 'OptionsAreEqual(right)' in function(config, 'bool Pcsx2Config::GSOptions::operator==(')
    for signature in ['bool Pcsx2Config::GSOptions::OptionsAreEqual(', 'bool Pcsx2Config::GSOptions::RestartOptionsAreEqual(', 'void Pcsx2Config::GSOptions::LoadSave(']:
        assert 'TextureReplacementMethod' in function(config, signature)
    vm = read('pcsx2/VMManager.cpp')
    assert 'ExtendedCompatibility::UseExtendedMemory(' in function(vm, 'void VMManager::LoadCoreSettings(')
    init = function(vm, 'VMBootResult VMManager::Initialize(')
    assert init.index('UpdateDiscDetails(true)') < init.index('memSetExtraMemMode(') < init.index('SysMemory::Reset()')
    rec = read('pcsx2/x86/ix86-32/iR5900.cpp')
    reserve = function(rec, 'static void recReserveRAM(')
    assert 'Ps2MemSize::MainRam' not in reserve
    assert reserve.count('Ps2MemSize::ExposedRam') >= 5
    assert 'Ps2MemSize::TotalRam >> 12' in rec
    vtlb = read('pcsx2/vtlb.cpp')
    handler = function(vtlb, 'PageFaultHandler::HandlerResult PageFaultHandler::HandlePageFault(')
    assert handler.index('ExtendedCompatibility::IsRAMOffset') < handler.index('m_PageProtectInfo[')
    assert 'Ps2MemSize::TotalRam >> __pageshift' in vtlb

    shader_helper = None
    for path in ['bin/resources/shaders/dx11/tfx.fx', 'bin/resources/shaders/vulkan/tfx.glsl', 'bin/resources/shaders/opengl/tfx_fs.glsl']:
        shader = read(path)
        helper = function(shader, 'float LegacyOpacityFactor(')
        assert shader_helper is None or fingerprint(helper) == fingerprint(shader_helper)
        shader_helper = helper
        blend = function(shader, 'void ps_blend(')
        assert '#if PS_LEGACY_OPACITY' in blend and 'C = LegacyOpacityFactor(C);' in blend
    for path in ['pcsx2/GS/Renderers/DX12/GSDevice12.cpp', 'pcsx2/GS/Renderers/DX11/GSDevice11.cpp', 'pcsx2/GS/Renderers/Vulkan/GSDeviceVK.cpp', 'pcsx2/GS/Renderers/OpenGL/GSDeviceOGL.cpp']:
        assert 'PS_LEGACY_OPACITY' in read(path) and 'sel.legacy_opacity' in read(path)
    renderer = read('pcsx2/GS/Renderers/HW/GSRendererHW.cpp')
    assert 'GSConfig.UseDebugBlend || m_conf.ps.legacy_opacity' in renderer
    swap = function(tc, 'void GSTextureCache::SourceMap::SwapTexture(')
    swap = swap.replace('GSTextureCache::SourceMap::', 'SourceMap::')
    helper = shader_helper.replace('min(', 'std::min(')
    harness = read('tools/extended/regression.cpp.in').replace('// SWAP', swap).replace('// SHADER_FACTOR', helper)
    compile_and_run(harness)
    ns = {'p': 'http://schemas.microsoft.com/appx/manifest/foundation/windows10'}
    manifest = ET.fromstring(read('pcsx2-uwp/Package.appxmanifest'))
    assert manifest.find('p:Identity', ns).attrib == {'Name': 'antdroidx.XBSX2Extended', 'Publisher': 'CN=antdroidx.XBSX2Extended', 'Version': '0.1.0.1'}
    for path in ROOT.rglob('*.vcxproj*'):
        if 'deps' not in path.parts and 'build' not in path.parts:
            ET.parse(path)
    print('PASS: production memory/opacity policies, async alpha updates, legacy/current hash preservation, restart/drain wiring, manifest and VS XML')


if __name__ == '__main__':
    main()
