"""Read-only checks for EMBER. Python 3.9+ standard library, no network access."""
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import time
import wave

ROOT = Path(__file__).resolve().parents[2]
SCHEDULE = '02_assets/File_schedule.csv'
INDEX = '02_assets/Work_index.csv'
SEQUENCE = {f'04_render/S01/Ember_{i:04d}.png' for i in range(1, 601)}


def check(condition, description):
    if not condition:
        raise SystemExit('FAILED    ' + description)


def table(path):
    with (ROOT / path).open('r', encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def read_list(path, column):
    entries = {}
    for row in table(path):
        k = row[column]
        p = PurePosixPath(k)
        check(k and not p.is_absolute() and p.as_posix() == k and '..' not in p.parts
              and '\\' not in k and ':' not in k and k != path, f'Invalid path in {path}')
        check(k not in entries, 'Duplicate ' + k)
        entries[k] = (int(row['bytes']), row['sha256'])
    return entries


def verify_file(key, entry):
    path = ROOT / key
    check(path.is_file() and not path.is_symlink() and ROOT in path.resolve().parents,
          'Missing or outside the package: ' + key)
    check(path.stat().st_size == entry[0], 'Size: ' + key)
    sha = hashlib.sha256()
    with path.open('rb') as source:
        if key in SEQUENCE:
            header = source.read(26)
            check(header[:8] == b'\x89PNG\r\n\x1a\n' and header[12:16] == b'IHDR' and
                  struct.unpack('>IIBB', header[16:26]) == (1920, 1080, 16, 2),
                  'PNG format: ' + key)
            sha.update(header)
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            sha.update(chunk)
    check(sha.hexdigest() == entry[1], 'SHA-256: ' + key)


def main():
    files = read_list(SCHEDULE, 'file')
    check({p for p in files if p.startswith('04_render/')} == SEQUENCE,
          'Expected the 600 individual S01 images')
    for i, (name, entry) in enumerate(files.items(), 1):
        verify_file(name, entry)
        if i % 4 == 0:
            time.sleep(.12)
    scope = read_list(INDEX, 'relative_path')
    check(len(scope) == 617 and set(scope) == {
        key for key in files if PurePosixPath(key).suffix in {'.blend', '.mp4', '.wav', '.png', '.jpg'}
    }, 'Work index')
    check(all(files.get(name) == entry for name, entry in scope.items()),
          'Index differs from the schedule')
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
    check(manifest['work_index']['sha256'] == files[INDEX][1], 'Work index SHA-256')
    check(manifest['files_excluding_schedule'] == len(files), 'File count')
    for entry in manifest['outputs'].values():
        check(scope[entry['path']] == (entry['bytes'], entry['sha256']),
              'Manifest: ' + entry['path'])
    frames = table('08_preview/checks/Frames.csv')
    check(len(frames) == 600, 'Frame ledger')
    for i, row in enumerate(frames, 1):
        key = '04_render/S01/' + row['file']
        check(key == f'04_render/S01/Ember_{i:04d}.png' and int(row['frame']) == i
              and (int(row['bytes']), row['SHA256']) == files[key] and row['CRC'] == 'OK',
              'Frame ledger: ' + key)
    audio = sorted(k for k in scope if k.endswith('.wav'))
    check(len(audio) == 3, 'Audio file count')
    for key in audio:
        with wave.open(str(ROOT / key), 'rb') as wav:
            check(wav.getparams()[:4] == (2, 2, 48000, 480000), 'Audio layout: ' + key)
    print(f'PASS    SHA-256    {len(files)} files (schedule excluded)    {len(scope)} work files')
    print('PASS    S01    600 RGB16 PNGs at 1920x1080    3 stereo PCM16 WAVs at 48000 Hz')
    print('MASTER    ' + files['07_output/Ember_1080p60.mp4'][1])


if __name__ == '__main__':
    main()
