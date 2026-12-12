"""Reproduce the RC1 caption assets, renderer and cache fingerprints on owned stock.

This optional Windows test does not start the game, run an installer, or modify
either input package. It uses only the hash-pinned public Alpha 1 delta decoder.
"""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import zipfile

from release import (BASE_MANIFEST, BASE_TOOL, NEXT_RELEASE, child, load, need,
                     require_new_output, save, sha, verify_bundle)
from rc_payload import ROOT, validate_target
from remaster_tables import BASE, CAP, REPO, RVA_SHIFT, TABLES, check_table, native, packed
from render_budget_2612 import port_gpu_2612_first_load
import cache_assets

sys.path.insert(0, str(REPO / 'dubbing'))
import build_captions as captions


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Materializer:
    """Reach only the requested hashes from the verified stock nodes."""
    def __init__(self, stock, work, baseline, bundle):
        need(sha(baseline / 'manifest.json') == BASE_MANIFEST, 'Wrong public baseline')
        self.tool = baseline / 'tools/xdelta3.exe'
        need(sha(self.tool) == BASE_TOOL, 'Unexpected xdelta executable')
        self.tmp = work
        self.manifests = {p: verify_bundle(p)[0] for p in (baseline, bundle)}
        self.rc = self.manifests[bundle]
        need(self.rc['releaseId'] == NEXT_RELEASE, 'Unexpected release ID')
        validate_target(self.rc)
        self.vectors = {p: {r['id']: r['hashes'] for k in ('inputs', 'profiles')
                            for r in m[k]} for p, m in self.manifests.items()}
        self.nodes = {}
        need(self.vectors[baseline]['stock'] == self.vectors[bundle]['stock'], 'Stock mismatch')
        for i, row in enumerate(self.rc['files']):
            path = child(stock, row['path'])
            pin = self.vectors[bundle]['stock'][i]
            need(sha(path) == pin, 'Unexpected stock file '+str(i))
            self.nodes[i, pin] = path
        for guard in self.rc['guards']:
            need(sha(child(stock, guard['path'])) == guard['sha256'], 'Unexpected guard')

    def node(self, package, profile, index):
        pin = self.vectors[package][profile][index]
        edges = self.manifests[package]['files'][index]['edges']
        if (index, pin) not in self.nodes:
            routes = {h: [] for i, h in self.nodes if i == index}
            while pin not in routes:
                count = len(routes)
                for edge in edges:
                    if edge['source'] in routes and edge['target'] not in routes:
                        routes[edge['target']] = routes[edge['source']] + [edge]
                need(len(routes) > count, 'No delta route')
            for edge in routes[pin]:
                source = self.nodes[index, edge['source']]
                delta = child(package, edge['path'])
                need(sha(delta) == edge['sha256'], 'Unexpected delta')
                target = self.tmp / (str(index) + '-' + edge['target'])
                subprocess.run([self.tool, '-d', '-D', '-R', '-s', source, delta, target],
                               check=True, timeout=300, creationflags=subprocess.CREATE_NO_WINDOW)
                need(sha(target) == edge['target'], 'Unexpected decoded hash')
                self.nodes[index, edge['target']] = target
        return self.nodes[index, pin]

    def assets(self, package, style):
        # The directory and the two requested root assets live in Data0000/0005.
        profile = 'k1-w1-d1-' + style
        with cache_assets.ProfilePackage({i-3: self.node(package, profile, i) for i in (3, 8)}) as data:
            return data.file('data.zip'), data.file('ConfigNames.bin')


def localized_strings(raw):
    old = load(captions.DATA / 'movie-unicode.json')
    new = load(CAP / 'movie-unicode.json')
    tutorial = load(CAP / 'tutorial-unicode.json')
    seen, updated, result = {}, set(), []
    for line in raw.decode('utf-16le').splitlines(keepends=True):
        match = re.fullmatch(r'(.*?) = "(.*)"\r\n', line)
        if match:
            key = match[1]
            if key in old:
                need(key not in seen, 'Duplicate old subtitle')
                seen[key] = match[2]
                continue
            need(key not in new, 'Subtitle key conflict')
            if key in tutorial:
                need(key not in updated, 'Duplicate tutorial key')
                updated.add(key)
                line = key + ' = "' + tutorial[key] + '"\r\n'
        result.append(line)
    need(seen == old and updated == set(tutorial), 'Unexpected baseline strings')
    result.extend(k + ' = "' + v + '"\r\n' for k, v in new.items())
    return ''.join(result).encode('utf-16le')


def game_archive(data, baseline, bundle, font):
    db = 'ca/res/bink_subtitles.db'
    dat = 'ca/res/config/unicode_KO.dat'
    before, names = data.assets(baseline, 'dub')
    original, names2 = data.assets(baseline, 'original')
    after, names3 = data.assets(bundle, 'dub')
    need(names == names2 == names3, 'Unexpected config name changes')
    with zipfile.ZipFile(io.BytesIO(original)) as base:
        db_bytes = base.read(db)
    changes = {db: captions.encode_movie_database(db_bytes, captions.db.globals_from_bytes(names),
                                                   load(CAP / 'movie-lines.json'))}
    radio = [r['speaker'] + ': ' + r['new'] for r in load(ROOT / 'radio.json')]
    takes = [r for rows in load(ROOT / 'movies.json').values() for r in rows]
    script = {s['id']: s['text'] for s in load(CAP / 'movie-script.json')}
    story = [t['text'] for t in takes] + [script[t['id']] for t in takes]
    story.extend(load(captions.DATA / 'movie-unicode.json').values())
    with zipfile.ZipFile(io.BytesIO(before)) as arc:
        changes[dat] = localized_strings(arc.read(dat))
        for mode, lines in [('radio', radio), ('story', story)]:
            member = 'ca/res/art/fonts/k' + mode + '19_KO.bmf'
            chars = {ord(ch) for text in lines for ch in text if ord(ch) >= 32}
            changes[member] = captions.font_bytes(arc.read(member), chars, font)
        need(set(changes) <= set(arc.namelist()), 'Missing member')
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w', allowZip64=False) as dest:
            for info in arc.infolist():
                name = info.filename
                dest.writestr(copy.copy(info), changes[name] if name in changes else arc.read(info))
    # Preserve the directory offset and sector count of the in-game archive.
    compact = stream.getvalue()
    footer = bytearray(compact[-22:])
    need(footer[:4] == b'PK\x05\x06' and footer[-2:] == b'\0\0', 'Unexpected ZIP footer')
    offset = struct.unpack_from('<I', footer, 16)[0]
    gap = len(before) + 1 - len(compact)
    need(gap >= 0 and len(before) % 2048 != 0, 'Unexpected archive size')
    struct.pack_into('<I', footer, 16, offset + gap)
    rebuilt = compact[:offset] + bytes(gap) + compact[offset:-22] + footer
    need(rebuilt == after, 'The localized data.zip could not be reproduced')
    return dict(sha256=digest(rebuilt), members={name: digest(raw) for name, raw in changes.items()})


def native_tables(data, baseline, bundle):
    results = {}
    variant, _, _ = native.frozen_tools()
    old_format = load(captions.DATA / 'tutorial-format.json')
    fmt = variant.format_table(load(CAP / 'tutorial-format.json'), old_format)[0]
    need(len(fmt) <= native.FORMAT_BYTES, 'Oversized tutorial format')
    for style, (path, _, _) in TABLES.items():
        table, _ = packed(load(path)['entries'])
        for wide in (0, 1):
            profile = 'k1-w%d-d1-%s' % (wide, style)
            raw = data.node(baseline, profile, 0).read_bytes()
            pe = native.pefile.PE(data=raw, fast_load=True)
            image = bytearray(raw)
            at = pe.get_offset_from_rva(BASE)
            image[at:at+native.AUTO_BYTES] = table
            if style == 'dub':
                at = pe.get_offset_from_rva(native.FORMAT_RVA + RVA_SHIFT)
                image[at:at+native.FORMAT_BYTES] = fmt.ljust(native.FORMAT_BYTES, b'\0')
            ck = pe.OPTIONAL_HEADER.get_field_absolute_offset('CheckSum')
            checksum = native.pefile.PE(data=image, fast_load=True).generate_checksum()
            struct.pack_into('<I', image, ck, checksum)
            target = data.node(bundle, profile, 0).read_bytes()
            need(image == target, 'Caption DLL mismatch: ' + profile)
            actual = native.pefile.PE(data=target, fast_load=True).get_data(BASE, native.AUTO_BYTES)
            results[profile] = dict(sha256=digest(image), **check_table(style, actual))
    return results


def check_cache(data, bundle):
    sources = {}
    for ident, vector in cache_assets.states(data.rc).items():
        for i, key in enumerate(vector):
            sources[i, key] = data.node(bundle, ident, i+3)
    expected = {r['name']: r for r in data.rc['cacheFiles']}
    observed = cache_assets.build(data.rc, sources)['files']
    need(len(observed) == len(expected) == 72, 'Unexpected cache inventory')
    for row in observed:
        ref = expected[row['name']]
        # The RC also recognizes historical cache hashes from earlier releases.
        need(row['hashes'] == ref['hashes'] and all(x in ref['nodes'] for x in row['nodes']),
             'Cache fingerprint mismatch: ' + row['name'])
    return dict(assets=len(observed), vectors=len(cache_assets.states(data.rc)),
                uniqueVolumes=len(sources))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('baseline', 'stock', 'bundle', 'font', 'out'):
        parser.add_argument('--' + arg, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'Run without -O')
    out = args.out.resolve()
    require_new_output(out, [args.baseline, args.stock, args.bundle, args.font])
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=out) as folder:
        data = Materializer(args.stock, Path(folder), args.baseline, args.bundle)
        renderer, _ = port_gpu_2612_first_load(data.node(args.bundle, 'stock', 1))
        need(renderer == data.node(args.bundle, 'k1-w1-d1-dub', 1).read_bytes(), 'Renderer mismatch')
        print('PASS 4K renderer', flush=True)
        assets = game_archive(data, args.baseline, args.bundle, args.font)
        print('PASS localized archive', flush=True)
        tables = native_tables(data, args.baseline, args.bundle)
        print('PASS native tables', flush=True)
        cache = check_cache(data, args.bundle)
    report = dict(status='PASS_OWNED_REMASTER', release=NEXT_RELEASE, renderer=digest(renderer),
                  manifest=sha(args.bundle/'manifest.json'), subtitles=assets, native=tables, cache=cache)
    save(out / 'report.json', report)
    print(json.dumps(report))


if __name__ == '__main__':
    main()
