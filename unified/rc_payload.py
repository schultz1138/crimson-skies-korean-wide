"""RC1 input validation. Reuse matching public deltas without running any binary."""
from pathlib import Path
import copy
import hashlib
import json
import shutil

from release import BASE_MANIFEST, NEXT_RELEASE, child, load, need, save, sha

ROOT = Path(__file__).resolve().parent / 'remaster'
GAME = '2612.708.1100.0'
PAYLOAD = '3fbb5d117aeac7844446bbb9db371e428fd9e21e1d8e863cbf11604d7403ee41'


def validate_target(manifest):
    # The tested Alpha 4 identity covered all file hashes, routes and cache data.
    # Normalize the release ID and tool signature only for this comparison.
    from release import BASE_TOOL
    reference = copy.deepcopy(manifest)
    reference['releaseId'] = 'CrimsonSkies-Unified-0.14.2-alpha.4'
    reference['tool']['sha256'] = BASE_TOOL
    data = (json.dumps(reference, ensure_ascii=False, indent=2) + '\n').replace('\n', '\r\n')
    need(hashlib.sha256(data.encode()).hexdigest() == PAYLOAD, 'The tested game payload changed')


def assemble(bundle, target, manifest, files):
    overlay = load(ROOT / 'overlay.json')
    need(overlay['schema'] == 1 and overlay['release'] == NEXT_RELEASE
         and overlay['sourceManifest'] == BASE_MANIFEST and overlay['verifiedPayload'] == PAYLOAD,
         'Wrong remaster overlay')
    need(manifest['supportedPackage']['version'] == GAME and
         manifest['releaseId'] == 'CrimsonSkies-Unified-0.14.2-alpha.1', 'Wrong game baseline')
    changes = overlay['patches']
    need(len(changes) == 35 and set(changes) == {
        p.relative_to(ROOT).as_posix() for p in (ROOT / 'patches').iterdir()
    }, 'Incomplete remaster delta set')
    result = copy.deepcopy(manifest)
    for index, row in overlay['files'].items():
        i = int(index)
        need(0 <= i < len(result['files']) and row['path'] == result['files'][i]['path'],
             'Unexpected target file')
        result['files'][i] = row
    result.update(profiles=overlay['profiles'], cacheFiles=overlay['cacheFiles'])
    validate_target(result)
    expected = {e['path']: e['sha256'] for row in result['files'] for e in row['edges']}
    need({k: v for k, v in expected.items() if files.get(k) != v} == changes,
         'Overlay does not describe the exact differences')
    target.mkdir()
    for name in files:
        if name in {'CrimsonSkiesSetup.exe','manifest.json','VERIFICATION.json',
                    'README.md','README.en.md','SIGNING.md'}:
            continue
        src = child(ROOT if name in changes else bundle, name)
        dest = child(target, name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        need(sha(dest) == expected.get(name, files[name]), 'Input changed: '+name)
    save(target / 'VERIFICATION.json', dict(
        release=NEXT_RELEASE, gameBuild=GAME, payloadReferenceSha256=PAYLOAD,
        radioRecordings=579, cinematicRecordings=70, cinematicPlacements=124,
        remasteredMovies=51, changedDeltas=len(changes), unchangedDeltas=len(expected)-len(changes),
        previousPayloadFirstLoadTests=2, rcGameplayVerified=False,
        limits=['RC1 live installation and gameplay pending','Extended gameplay and ending pending']))
    return result
