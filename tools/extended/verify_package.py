"""Validate identity, CPU, runtime resources and forbidden payloads before upload."""
from pathlib import Path
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
NS = {'p': 'http://schemas.microsoft.com/appx/manifest/foundation/windows10'}


def main():
    output = Path(sys.argv[1]).resolve()
    bundles = sorted([*output.rglob('*.msixbundle'), *output.rglob('*.appxbundle')])
    assert len(bundles) == 1, f'Expected exactly one bundle, got {bundles}'
    bundle = bundles[0]
    with zipfile.ZipFile(bundle) as outer:
        assert 'AppxSignature.p7x' in outer.namelist(), 'Bundle is unsigned'
        packages = [p for p in outer.namelist() if p.endswith(('.msix', '.appx'))]
        assert packages, 'No application packages in bundle'
        x64_count = 0
        for name in packages:
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as package:
                manifest = ET.fromstring(package.read('AppxManifest.xml'))
                identity = manifest.find('p:Identity', NS).attrib
                assert identity['Name'] == 'antdroidx.XBSX2Extended'
                assert identity['Publisher'] == 'CN=antdroidx.XBSX2Extended'
                assert identity['Version'] == '0.1.0.1'
                if identity.get('ProcessorArchitecture', 'neutral') != 'x64':
                    assert identity.get('ResourceId'), 'Non-resource application package is not x64'
                    continue
                x64_count += 1
                names = package.namelist()
                assert not any(Path(p).suffix.lower() in {'.iso', '.chd', '.cso', '.rom', '.pfx', '.elf'} for p in names)
                capabilities = {c.attrib['Name'] for c in manifest.find('p:Capabilities', NS)}
                assert {'codeGeneration', 'expandedResources', 'broadFileSystemAccess'} <= capabilities
                executable = manifest.find('p:Applications/p:Application', NS).attrib['Executable'].replace('\\', '/')
                pe = package.read(executable)
                offset = struct.unpack_from('<I', pe, 0x3c)[0]
                assert pe[offset:offset + 4] == b'PE\0\0'
                assert struct.unpack_from('<H', pe, offset + 4)[0] == 0x8664
                shader = package.read('resources/shaders/dx11/tfx.fx').decode()
                assert 'PS_LEGACY_OPACITY' in shader and 'LegacyOpacityFactor' in shader
                assert 'resources/GameIndex.yaml' in names
                for dll in ['SDL3.dll', 'freetype.dll', 'libpng16.dll', 'zstd.dll']:
                    assert dll in names, f'Missing {dll}'
        assert x64_count == 1
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    info = {'name': 'XBSX2 Extended', 'version': '0.1.0-preview.1', 'source_commit': sha,
            'run': os.environ.get('GITHUB_RUN_ID'), 'target': 'Xbox Series X|S x64 AVX2',
            'gameplay_validation': 'Pending physical Xbox acceptance; compilation is not gameplay validation.'}
    (bundle.parent / 'BUILD_INFO.json').write_text(json.dumps(info, indent=2) + '\n')
    checksum_files = [bundle, *(bundle.parent.glob('*.cer'))]
    sums = ''.join(hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n' for p in checksum_files)
    (bundle.parent / 'SHA256SUMS.txt').write_text(sums)
    print(f'PASS: signed x64 bundle, distinct identity, D3D shader, required capabilities and DLLs: {bundle.name}')


if __name__ == '__main__':
    main()
