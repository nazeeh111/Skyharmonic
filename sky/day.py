"""Prepare an entire UTC archive day before opening the offline matcher.

Only a date is used. Never send the recording, site, selected windows or a
query about a particular flight. Keep cache hits completely offline.
"""
from __future__ import annotations

import argparse
from contextlib import closing
import datetime as dt
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import struct
import subprocess
import sys
import urllib.error
from urllib.request import urlopen
import zlib

from . import archive, bundle
from .server import DATA, ROOT


def require(ok, message):
    if not ok:
        raise ValueError(message)


def tag_for(day):
    day = dt.date.fromisoformat(day)
    require(2000 <= day.year < 2100, 'Choose an archive date in this century.')
    return 'v' + day.strftime('%Y.%m.%d') + '-planes-readsb-prod-0'


def regular_or_new(path):
    require(not path.is_symlink() and (not path.exists() or path.is_file()),
            'Use regular files in the private cache.')


def check_source(meta, tag):
    source = meta['source']
    require(source.get('kind') == 'archive' and source.get('provider') == 'adsb.lol'
            and source.get('release') == tag and source.get('member_limit') is None,
            'This index is for a different day or an excerpt. No files were replaced.')
    require(source.get('sha256') and all(re.fullmatch('[a-f0-9]{64}', digest)
            for digest in source['sha256']), 'Missing source checksums.')
    require(meta['positions'] > 0 and meta['flights'] > 0, 'No eligible flight reports.')
    t0 = dt.datetime.strptime(tag[1:11], '%Y.%m.%d').replace(tzinfo=dt.timezone.utc).timestamp()
    require(meta['t0'] < t0 + 86400 and meta['t1'] >= t0, 'Index times do not cover that date.')


def check_bundle(path, tag):
    """Check the archive directory. Observation blocks are checked on use."""
    regular_or_new(path)
    with path.open('rb') as fp:
        size = os.fstat(fp.fileno()).st_size
        require(size >= 56 and fp.read(8) == bundle.MAGIC, 'Unexpected .sky format.')
        fp.seek(-44, 2)
        digest, length, end = struct.unpack('<32sI8s', fp.read(44))
        require(end == bundle.MAGIC and 0 < length <= min(size - 52, 32*1024**2),
                'Invalid .sky directory length.')
        fp.seek(-44-length, 2)
        raw = fp.read(length)
    require(sha256(raw).digest() == digest, 'Directory checksum failed. Preserve the old file.')
    reader = zlib.decompressobj()
    decoded = reader.decompress(raw, 128*1024**2+1)
    require(reader.eof and not reader.unused_data and len(decoded) <= 128*1024**2,
            'Invalid archive directory stream.')
    data = json.loads(decoded)
    meta = data['summary']
    require(data['version'] == 1 and data['point_bytes'] == archive.PACK.size and
            data['slot_seconds'] == archive.BUCKET and len(data['flights']) == meta['flights'] and
            data['blocks'] and sum(row[1] for row in meta['histogram']) == meta['positions'],
            'Incomplete directory. No files were replaced.')
    check_source(meta, tag)
    return meta


def checked_parts(raw, tag, folder):
    listing = json.loads(raw)
    require(listing['tag_name'] == tag, 'Unexpected release tag.')
    prefix = f'https://github.com/adsblol/globe_history_{tag[1:5]}/releases/download/{tag}/'
    parts = {}
    for asset in listing['assets']:
        name = asset['name']
        if '.tar' not in name:
            continue
        require(re.fullmatch(re.escape(tag)+r'\.tar(?:\.[a-z]{2})?', name)
                and name not in parts and asset['browser_download_url'] == prefix+name
                and type(asset['size']) is int and 0 < asset['size'] <= 3_000_000_000
                and re.fullmatch('sha256:[0-9a-f]{64}', asset.get('digest') or ''),
                'Unexpected release name, size, digest or download location.')
        parts[name] = asset
    require(0 < len(parts) <= 40, 'No supported daily archive was published for this date.')
    if tag+'.tar' in parts:
        require(len(parts) == 1, 'Mixed archive formats.')
    else:
        expected = [tag+'.tar.'+chr(97+i//26)+chr(97+i%26) for i in range(len(parts))]
        require(sorted(parts) == expected, 'The archive listing is missing a part.')
    for name in parts:
        regular_or_new(folder/name)
        if (folder/name).exists():
            require((folder/name).stat().st_size <= parts[name]['size'], 'Oversized cached archive part.')
    return [(folder/name, parts[name]) for name in sorted(parts)]


def fetch_parts(day, folder, offline=False):
    tag = tag_for(day)
    manifest = folder/(tag+'.json')
    regular_or_new(manifest)
    if manifest.exists():
        raw = manifest.read_bytes()
    else:
        require(not offline, 'No cached release manifest. Run again online with the same date.')
        url = f'https://api.github.com/repos/adsblol/globe_history_{tag[1:5]}/releases/tags/{tag}'
        with urlopen(url, timeout=45) as response:
            require(response.status == 200, 'The archive listing was unavailable.')
            raw = response.read(4*1024**2+1)
    require(len(raw) <= 4*1024**2, 'Unexpected manifest size.')
    parts = checked_parts(raw, tag, folder)
    print('Archive size %.2f GB in %d part(s).' %
          (sum(a['size'] for _, a in parts)/1e9, len(parts)), flush=True)
    if not manifest.exists():
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        with manifest.open('xb') as fp:
            fp.write(raw)
    for dest, info in parts:
        if not dest.exists() or dest.stat().st_size < info['size']:
            require(not offline, 'Incomplete local parts. Run again online with the same date.')
            subprocess.run(['curl','--disable','--fail','--show-error','--location','--proto','=https',
                            '--proto-redir','=https','--retry','2','--continue-at','-','--output',
                            str(dest),info['browser_download_url']],check=True)
        require(dest.stat().st_size == info['size'], 'Incomplete daily download.')
    return [path for path, _ in parts], manifest


def prepare_day(day, offline=False, data=DATA, cache=ROOT/'.local'/'sources'):
    """Reuse a checked bundle, a finished SQLite day, or verified split parts."""
    tag = tag_for(day)
    name = dt.date.fromisoformat(day).isoformat()
    index, target = data/(name+'.sqlite'), data/(name+'.sky')
    for folder in (data, cache):
        require(not folder.is_symlink() and folder.resolve().is_relative_to((ROOT/'.local').resolve()),
                'Use the private project cache.')
    regular_or_new(target)
    if not target.exists():
        regular_or_new(index)
        if not index.exists():
            parts, manifest = fetch_parts(day, cache, offline)
            print('Checking all release digests and building the resumable day index…', flush=True)
            archive.bulk(parts, manifest, index, resume=True)
        with closing(archive.connect(index)) as db:
            check_source(archive.summary(db), tag)
            require(db.execute('PRAGMA quick_check').fetchone()[0]=='ok', 'Local index check failed.')
        print('Writing the browser archive…', flush=True)
        bundle.make_bundle(index, target)
    else:
        print('Found a local .sky file. Checking its directory without downloading anything.', flush=True)
    meta = check_bundle(target,tag)
    print(f"Ready · {meta['positions']:,} observations in {meta['flights']:,} flight segments")
    print('Choose this file under Local traffic archive in Sound match.')
    print(target.resolve())
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('date', nargs='?', help='UTC day in YYYY-MM-DD format')
    parser.add_argument('--offline', action='store_true', help='Use local files only.')
    args = parser.parse_args()
    os.umask(0o077)
    try:
        if not args.date:
            print('Prepare a public traffic day. New days need an internet connection and several GB.')
            print('Only a UTC date is needed. Leave the recording and site details out.')
        day = args.date or input('UTC date (YYYY-MM-DD) > ').strip()
        prepare_day(day,args.offline)
    except urllib.error.HTTPError as e:
        parser.exit(1,f'Daily archive unavailable (HTTP {e.code}). Check the date or retry later.\n')
    except (OSError,ValueError,KeyError,TypeError,EOFError,sqlite3.Error,subprocess.CalledProcessError,zlib.error) as e:
        parser.exit(1,f'Could not prepare the day. {e}\nCompleted files are preserved.\n')


if __name__=='__main__':
    main()
