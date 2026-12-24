"""Compile the production Direct3D shader with both legacy modes and ROV paths."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def main():
    sdk = Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)')) / 'Windows Kits/10/bin'
    compiler = sdk / '10.0.26100.0/x64/fxc.exe'
    if not compiler.exists():
        raise RuntimeError('Windows SDK 26100 fxc is required for Direct3D shader validation')
    shader = ROOT / 'bin/resources/shaders/dx11/tfx.fx'
    text = shader.read_text()
    defaults = text.split('#ifndef PS_FST', 1)[1].split('#endif', 1)[0]
    base = dict(re.findall(r'^#define (PS_\w+)\s+(\S+)', defaults, re.M))
    base.update({'PS_FST': '0', 'PIXEL_SHADER': '1', 'DX12': '1', 'PS_BLEND_A': '0', 'PS_BLEND_B': '1', 'PS_BLEND_D': '1'})
    count = 0
    with tempfile.TemporaryDirectory(prefix='xbsx2-shaders-') as directory:
        for legacy in [0, 1]:
            for alpha_source in [0, 2]:
                for rov in [0, 1]:
                    macros = dict(base, PS_LEGACY_OPACITY=str(legacy), PS_BLEND_C=str(alpha_source), PS_ROV_COLOR=str(rov))
                    args = [str(compiler), '/nologo', '/T', 'ps_5_1', '/E', 'ps_main', '/Fo', str(Path(directory) / f'{count}.cso')]
                    args += [arg for name, value in macros.items() for arg in ['/D', f'{name}={value}']]
                    result = subprocess.run(args + [str(shader)], text=True, capture_output=True)
                    if result.returncode:
                        raise RuntimeError(f'Shader failed (legacy={legacy}, alpha={alpha_source}, rov={rov}):\n{result.stdout}\n{result.stderr}')
                    count += 1
    print(f'PASS: {count} production Direct3D pixel shader variants compile (legacy on/off, source/fixed alpha, ROV on/off)')


if __name__ == '__main__':
    main()
