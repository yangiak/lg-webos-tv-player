#!/usr/bin/env python3
"""Check actual IPK members, application references, shared files and notices."""
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tarfile

ROOT = Path(__file__).resolve().parent.parent


def verify(filename):
    raw = Path(filename).read_bytes()
    assert raw[:8] == b'!<arch>\n', 'Invalid ar magic'
    offset = 8
    members = {}
    while offset < len(raw):
        header = raw[offset:offset + 60]
        assert len(header) == 60 and header[58:60] == b'`\n', 'Invalid ar header'
        name = header[:16].decode('ascii').strip().rstrip('/')
        size = int(header[48:58])
        assert size >= 0 and name not in members, 'Invalid/duplicate ar member'
        offset += 60
        members[name] = raw[offset:offset + size]
        assert len(members[name]) == size, 'Truncated member'
        offset += size + size % 2
    assert offset == len(raw), 'Truncated ar padding'
    assert list(members) == ['debian-binary', 'control.tar.gz', 'data.tar.gz']
    assert members['debian-binary'] == b'2.0\n'

    def unpack(name):
        with tarfile.open(fileobj=io.BytesIO(members[name]), mode='r:gz') as archive:
            files = {}
            for entry in archive.getmembers():
                assert not entry.name.startswith('/') and '..' not in entry.name.split('/')
                assert not entry.issym() and not entry.islnk(), 'Unexpected link'
                if entry.isfile():
                    key = entry.name.removeprefix('./')
                    assert key not in files, 'Duplicate tar member'
                    files[key] = archive.extractfile(entry).read()
            return files

    control = unpack('control.tar.gz')['control'].decode('utf-8')
    files = unpack('data.tar.gz')
    manifests = [name for name in files if name.endswith('/appinfo.json')]
    assert len(manifests) == 1, 'Expected exactly one app'
    info = json.loads(files[manifests[0]])
    app_id = info['id']
    source = {'io.github.lgwebos.vod': 'webos-app', 'io.github.lgwebos.live': 'live-app'}[app_id]
    assert info == json.loads((ROOT / source / 'appinfo.json').read_text(encoding='utf-8'))
    prefix = 'usr/palm/applications/' + app_id + '/'
    assert manifests[0] == prefix + 'appinfo.json'
    assert all(name.startswith(prefix) for name in files), 'Unexpected payload location'
    assert f'Package: {app_id}\n' in control
    assert f"Version: {info['version']}\n" in control
    assert 'Architecture: all\n' in control
    for key in ['main', 'icon', 'largeIcon', 'splashBackground']:
        assert prefix + info[key] in files, 'Missing ' + key
    html = files[prefix + info['main']].decode('utf-8')
    for ref in re.findall(r'(?:src|href)="([^"?#]+\.(?:js|css))"', html):
        if not re.match(r'https?://', ref):
            assert prefix + ref in files, 'Missing HTML reference: ' + ref
    for notice in ['LICENSE', 'NOTICE.md']:
        assert files[prefix + notice] == (ROOT / notice).read_bytes(), 'Changed/missing ' + notice
    shared = ROOT / source / 'shared.txt'
    if shared.exists():
        assert prefix + 'shared.txt' not in files
        for name in shared.read_text(encoding='utf-8').splitlines():
            if name and not name.startswith('#'):
                assert files[prefix + name] == (ROOT / 'webos-app' / name).read_bytes()
    for name in ['vendor/hls.light.min.js', 'vendor/hls.js-LICENSE.txt']:
        assert files[prefix + name] == (ROOT / 'webos-app' / name).read_bytes()
    print('PASS:', Path(filename).name, 'files=' + str(len(files)), 'sha256=' + hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Usage: python3 tools/verify-ipk.py <file.ipk> [...]')
    for argument in sys.argv[1:]:
        verify(argument)
