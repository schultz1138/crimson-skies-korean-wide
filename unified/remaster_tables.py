"""Build and read back each 2612 caption table. No game process is accessed."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import struct
import sys

from release import NEXT_RELEASE, load, need, verify_bundle
from rc_payload import ROOT, validate_target

REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / 'dubbing/captions'))
import native_inplace as native

RVA_SHIFT = 0x24000
BASE = native.AUTO_RVA + RVA_SHIFT
CAP = ROOT / 'captions'
ORIGINAL = REPO / 'pipeline/assets/localization/native_captions.json'
TABLES = {
    'original': (ORIGINAL, 1901, '9b71f79fe0659760e40c5cebc5e3e8e6f08f3a176da73fc3aa8fbef3091f07ed'),
    'dub': (CAP / 'native_captions.json', 1905, '5d2dd026e3d9c3c2d0ea3976ee4c3133e58710e99713afa5ce8c6b9d9c8090a7'),
}


def packed(entries, address=BASE):
    _, _, source = native.frozen_tools()
    raw, meta = source.pack_dictionary(entries, address)
    need(len(raw) <= native.AUTO_BYTES and raw[-4:] == struct.pack('<f', .25), 'Invalid table size or fade')
    return raw[:-4].ljust(native.AUTO_BYTES - 4, b'\0') + raw[-4:], meta


def check_table(style, actual=None):
    path, expected, pin = TABLES[style]
    entries = load(path)['entries']
    reference = load(ORIGINAL)['entries']
    need(len(entries) == len(reference) == 1805, 'Missing audio entries')
    _, _, source = native.frozen_tools()
    data, meta = packed(entries)
    # The source pin covers the meaningful prefix followed by the unpadded fade.
    compact = data[:meta['bytes'] - 4] + data[-4:]
    need(hashlib.sha256(compact).hexdigest() == pin, 'Unreviewed caption source')
    if actual is not None:
        need(data == actual, 'Installed caption bytes differ')
    def at(ptr, size):
        i = ptr - BASE
        need(0 <= i <= len(data) - size and size > 0, 'Caption pointer outside relocated table')
        return data[i:i+size]

    names = set()
    parts = 0
    for index, (entry, old) in enumerate(zip(entries, reference)):
        name = entry['basename']
        raw = name.encode('ascii')
        need(name not in names and name == old['basename'] and entry['duration'] == old['duration'],
             'Duplicate or changed audio identity')
        names.add(name)
        key, size, duration, count, filename, table, zero, reserved = struct.unpack_from(
            '<IIfIIIII', data, 32 * index)
        need(key == source.fnv(name) and len(raw) == size and at(filename, size+1) == raw+b'\0',
             'Filename lookup failed at record '+str(index))
        need(0 < count == len(entry['parts']) and not zero and not reserved and
             abs(duration-entry['duration']) < .0001, 'Invalid caption header')
        last = -1
        for j, line in enumerate(entry['parts']):
            begin, ptr, length, end = struct.unpack('<fIIf', at(table + j*16, 16))
            stop = entry['parts'][j+1]['offset'] if j+1 < count else duration
            need(math.isfinite(end) and last < begin < end and abs(begin-line['offset']) < .0001
                 and abs(end-stop) < .0001, 'Invalid caption time')
            need(at(ptr, length) == line['text'].encode('utf-16le')+b'\0\0', 'Caption read-back failed')
            last = begin
            parts += 1
    need(parts == expected, 'Incomplete part list')
    return dict(lookups=len(names), parts=parts)


def check_catalogs():
    radio = load(ROOT / 'radio.json')
    films = load(ROOT / 'movies.json')
    cues = [r for rs in films.values() for r in rs]
    need(len(radio) == len({r['id'] for r in radio}) == 579 and
         len({r['file'] for r in radio}) == 564, 'Radio coverage changed')
    need(len(films) == 51 and len(cues) == 124 and len({c['no'] for c in cues}) == 70,
         'Cinematic coverage changed')
    script = load(CAP / 'movie-script.json')
    lines = load(CAP / 'movie-lines.json')
    words = load(CAP / 'movie-unicode.json')
    need(len(script) == 281 and len(lines) == len(words) == 340, 'Incomplete script')
    need({x['unicodeKey']: x['text'] for x in lines} == words, 'Movie text mismatch')
    pages = load(CAP / 'movie-pages.json')
    grouped = {}
    for page in pages:
        need(0 < page['start'] < page['end'] and 1 <= len(page['lines']) <= 2,
             'Invalid cinematic page')
        grouped.setdefault(page['id'], []).extend(page['lines'])
    need(len(pages) == 320 and sum(map(len, grouped.values())) == len(lines) and
         {p['id'] for p in pages if p['changed']} == {c['id'] for c in cues},
         'Cinematic page coverage changed')
    need({s['id']: s['text'].split() for s in script} ==
         {key: ' '.join(values).split() for key, values in grouped.items()}, 'Cinematic script mismatch')
    edits = load(CAP / 'radio-changes.json')
    need(len(edits) == len({e['id'] for e in edits}) == 442 and
         {e['id'] for e in edits} <= {r['id'] for r in radio}, 'Radio edit coverage changed')
    tutorial = load(CAP / 'tutorial-unicode.json')
    need(len(tutorial) == len(load(CAP/'tutorial-format.json')['entries']) == 42, 'Missing tutorial text')
    return dict(radio=len(radio), cinematicCues=len(cues), tutorial=len(tutorial))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path)
    args = parser.parse_args()
    if args.bundle:
        manifest, _ = verify_bundle(args.bundle)
        need(manifest['releaseId'] == NEXT_RELEASE, 'Wrong RC identity')
        validate_target(manifest)
    print(json.dumps(dict(catalogs=check_catalogs(), tables={s:check_table(s) for s in TABLES})))


if __name__ == '__main__':
    main()
