"""Reconstruct the 2612 unified installer from owned stock and public 2611 deltas."""

import argparse
import json
from pathlib import Path
import shutil

from build import compile_setup, run, save, sha, TOOL_SHA
from port_2611_native import require
from build_2611 import route, replace_component_edges
from port_2612_gpu import GPU_SHA, port_gpu_2612
from port_2612_host import HOST_2612
from port_2612_native import NATIVE_2611, NATIVE_2612, NativePort
from release import finish_reconstruction, record_preparation, require_new_output, verify_bundle

BUILD = '2612.708.1100.0'
RELEASE = 'CrimsonSkies-Unified-0.14.2-alpha.1'
PREVIOUS_RELEASE = 'CrimsonSkies-Unified-0.14.1-beta.1'
BASE_MANIFEST = 'ff1ded3674f12fe8171e9ffacee53ac1712865f0a625fff5e0f7e4ee585be0d5'
GUARD_PINS = {
    'appxmanifest.xml': 'ac3b56f094c38e3bb4d229e180716f52b8b62ca8ac5cb98b8f228e4f3eea573f',
    'EmuMenu/EmuMenu.dll': '773004e08a998143731d62950e4176a4dad7ef4dc080a0881caa5795cbdc6078',
}


def build(stock, previous_native, beta, out):
    stock, previous_native, beta, out = (p.resolve() for p in (stock,previous_native,beta,out))
    require_new_output(out,[stock,previous_native.parent,beta,Path(__file__).resolve().parent.parent])
    require(sha(beta/'manifest.json') == BASE_MANIFEST, 'Use the public 2611 Beta 1 installer')
    manifest, members = verify_bundle(beta)
    tool = beta/'tools/xdelta3.exe'
    require(sha(tool) == TOOL_SHA and sha(previous_native) == NATIVE_2611, 'Unexpected 2611 source')
    source = next(x['hashes'] for x in manifest['inputs'] if x['id']=='stock')
    hashes = [NATIVE_2612, GPU_SHA, *source[2:]]
    for row, expected in zip(manifest['files'],hashes):
        require(sha(stock/row['path'])==expected, 'Unexpected 2612 original: '+row['path'])
    for guard in manifest['guards']:
        path = stock/guard['path']
        pinned = GUARD_PINS.get(guard['path'],guard['sha256'])
        require(sha(path)==pinned, 'Unexpected 2612 guard: '+guard['path'])
        guard.update(sha256=pinned,bytes=path.stat().st_size)

    work, bundle = out/'work', out/RELEASE
    work.mkdir(parents=True)
    for member in members:
        if member in {'CrimsonSkiesSetup.exe','VERIFICATION.json','manifest.json','README.md','README.en.md',
                      'README.2611.ko.md','README.2611.en.md'}:
            continue
        dest = bundle/member
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(beta/member,dest)
    start_id = 1+max(int(Path(e['path']).stem) for row in manifest['files'] for e in row['edges'])
    for row in manifest['files'][:2]:
        for edge in row['edges']:
            (bundle/edge['path']).unlink()

    native = manifest['files'][0]
    stock_native = stock/native['path']
    port = NativePort(previous_native,stock_native,HOST_2612)
    mapped = {NATIVE_2611:NATIVE_2612}
    old_files = {NATIVE_2611:previous_native}
    evidence = {}
    native_files = []
    for identity in dict.fromkeys(row['hashes'][0] for row in manifest['profiles']):
        if identity == NATIVE_2611:
            continue
        for edge in route(native['edges'],NATIVE_2611,identity):
            end = edge['target']
            if end not in old_files:
                decoded = work/(end[:16]+'.2611.dll')
                run([tool,'-d','-D','-R','-s',old_files[edge['source']],beta/edge['path'],decoded])
                require(sha(decoded)==end,'Published 2611 Native delta reconstruction failed')
                old_files[end] = decoded
        content, proof = port.port(old_files[identity])
        output = work/(identity[:16]+'.2612.dll')
        output.write_bytes(content)
        native_files.append(output)
        mapped[identity] = sha(output)
        evidence[identity] = dict(proof,target=mapped[identity])
        print(f'Native 2612 variant {identity[:12]} verified',flush=True)
    gpu, gpu_evidence = port_gpu_2612(stock/'VGPUDX12.dll')
    gpu_output = work/'gpu2612.dll'
    gpu_output.write_bytes(gpu)
    patched_gpu = sha(gpu_output)

    next_id = replace_component_edges(tool,bundle,work,native,stock_native,native_files,start_id)
    gpu_row = manifest['files'][1]
    replace_component_edges(tool,bundle,work,gpu_row,stock/gpu_row['path'],[gpu_output],next_id)
    for profile in manifest['profiles']:
        profile['hashes'][0] = mapped[profile['hashes'][0]]
        profile['hashes'][1] = patched_gpu if profile['wide'] else GPU_SHA
    manifest['inputs'] = [dict(id='stock',hashes=hashes)]
    manifest['releaseId'] = RELEASE
    manifest['supportedPackage']['version'] = BUILD
    save(bundle/'manifest.json',manifest)
    compile_setup(bundle,work/'compile')
    for lang, name in [('ko','README.md'),('en','README.en.md')]:
        shutil.copyfile(Path(__file__).with_name(f'README.2612.{lang}.md'), bundle/name)
    save(bundle/'VERIFICATION.json',dict(status='OFFLINE_2612_RECONSTRUCTION',
         gameBuild=BUILD,sourceRelease=PREVIOUS_RELEASE,stockGameVolumesReused=26,
         reusedAssetDeltas=sum(len(row['edges']) for row in manifest['files'][2:]),
         nativeVariants=evidence,gpu=gpu_evidence,gameplayVerified=False))
    record_preparation(bundle,out/'preparation.json')
    report = finish_reconstruction(bundle,out/'preparation.json',out/'release')
    print(json.dumps(report,ensure_ascii=False),flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('stock','previous-native','beta','out'):
        cli.add_argument('--'+arg,type=Path,required=True)
    options = cli.parse_args()
    build(options.stock,options.previous_native,options.beta,options.out)
