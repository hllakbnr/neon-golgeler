#!/usr/bin/env python3
"""pck.py sınamaları. Kullanım: python3 tools/test_pck.py <godot ile dışa aktarılmış .pck> [godot ikilisi]"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import pck

src = sys.argv[1]
godot = sys.argv[2] if len(sys.argv) > 2 else 'godot'
tmp = tempfile.mkdtemp()


def test_reads_exported_pack():
    p = pck.read(src)
    names = [e['path'] for e in p['entries']]
    assert len(names) > 10, len(names)
    assert any(n.endswith('project.binary') for n in names), names[:5]
    assert p['ver'][:2] == (4, 7), p['ver']


def test_subset_roundtrip_keeps_content():
    p = pck.read(src)
    sub = [e for e in p['entries'] if e['path'].endswith('project.binary') or e['path'].endswith('.json')][:5]
    out = os.path.join(tmp, 'sub.pck')
    pck.write(out, p['ver'], sub)
    q = pck.read(out)
    assert [e['path'] for e in q['entries']] == [e['path'] for e in sub]
    assert [e['md5'] for e in q['entries']] == [e['md5'] for e in sub]
    assert all(a['data'] == b['data'] for a, b in zip(q['entries'], sub))


def test_godot_loads_written_pack():
    p = pck.read(src)
    prefix = 'res://' if p['entries'][0]['path'].startswith('res://') else ''
    out = os.path.join(tmp, 'deneme.pck')
    pck.write(out, p['ver'], [{'path': prefix + '_pcktest/merhaba.txt', 'data': b'merhaba 4.7'}])
    r = subprocess.run([godot, '--headless', '--path', os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        '-s', 'res://tools/pck_load_test.gd', '--', out], capture_output=True, text=True, timeout=120)
    assert 'PCK_OKUNDU=merhaba 4.7' in r.stdout, r.stdout[-800:] + r.stderr[-800:]


for name, fn in list(globals().items()):
    if name.startswith('test_'):
        fn()
        print('GEÇTİ', name)
print('pck sınamaları tamam')


def _patch(base, ver=100):
    out = tempfile.mkdtemp()
    bf = os.path.join(out, 'old_base.json')
    json.dump(base, open(bf, 'w'))
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'patch_build.py'), src, str(ver), out, 'x.exe'],
                       capture_output=True, text=True, env=dict(os.environ, NG_BASE_FILE=bf), cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    assert r.returncode == 0, r.stderr[-800:]
    return json.load(open(os.path.join(out, 'version.json'))), out


def _base_from_src():
    out = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'patch_build.py'), src, '99', out, 'x.exe'],
                       capture_output=True, text=True, env=dict(os.environ, NG_BASE_FILE='/yok'), cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    assert r.returncode == 0, r.stderr[-800:]
    return json.load(open(os.path.join(out, 'base.json')))


def test_engine_change_forces_full_download():
    b = _base_from_src()
    b['engine'] = [4, 3, 0]
    info, _ = _patch(b)
    assert 'patch' not in info and info['base'] == 100, info


def test_critical_change_forces_full_download():
    b = _base_from_src()
    key = [k for k in b['files'] if k.endswith('project.binary')][0]
    b['files'][key] = 'eski'
    info, _ = _patch(b)
    assert 'patch' not in info, info


def test_small_change_makes_patch_with_that_file():
    b = _base_from_src()
    key = [k for k in b['files'] if k.endswith('.json') or k.endswith('.ogg') or 'imported' in k][0]
    b['files'][key] = 'eski'
    info, out = _patch(b)
    assert info.get('patch') == 'yama.pck' and info['base'] == 99, info
    names = [e['path'] for e in pck.read(os.path.join(out, 'yama.pck'))['entries']]
    assert key in names, (key, names)


for name, fn in list(globals().items()):
    if name.startswith('test_') and name in ('test_engine_change_forces_full_download', 'test_critical_change_forces_full_download',
                                             'test_small_change_makes_patch_with_that_file'):
        fn()
        print('GEÇTİ', name)
