#!/usr/bin/env python3
"""Add the 32-bit half of the target's runtime APEX to the donor's runtime APEX.

usage: build_runtime_apex.py DONOR_APEX TARGET_APEX|- OUTPUT WORKDIR TOOLS SECURITY [link=PATH:DESTINATION|file=PATH:LOCALFILE ...]
With "-" nothing is merged; link= adds symbolic links with the metadata of lib64/libutils.so; file= replaces a file.
The donor's 64-bit files are kept as they are; an overlap is an error.
"""
import os, re, shutil, struct, subprocess, sys, zipfile, hashlib
donor, target, out, work, tools, sec, *links = sys.argv[1:]
env = dict(os.environ, PATH=f'{tools}:/usr/sbin:{os.environ["PATH"]}', MKE2FS_CONFIG=f'{tools}/mke2fs.conf')
def run(*c, **k):
    r = subprocess.run(c, env=env, capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f'FAILED: {" ".join(c)}\n{r.stdout}{r.stderr}')
    return r.stdout + r.stderr
def dbg(img, cmds):
    return subprocess.run(['debugfs', '-f', '-', img], input='\n'.join(cmds) + '\n', env=env, capture_output=True, text=True).stdout
shutil.rmtree(work, ignore_errors=True)
trees, meta = {}, {}
for name, apex in (('donor', donor), ('target', target)):
    if apex == '-': continue
    d = f'{work}/{name}'; os.makedirs(d + '/tree')
    with zipfile.ZipFile(apex) as z: z.extract('apex_payload.img', d)
    img = d + '/apex_payload.img'
    dbg(img, [f'rdump / {d}/tree'])
    for b, ds, fs in os.walk(d + '/tree'):
        for f in ds + fs:
            rel = os.path.relpath(os.path.join(b, f), d + '/tree')
            o = dbg(img, [f'stat "/{rel}"', f'ea_get "/{rel}" security.selinux'])
            mode = re.search(r'Mode:\s+(\d+)', o)[1]; u, g = re.search(r'User:\s+(\d+)\s+Group:\s+(\d+)', o).groups()
            label = re.search(r'(u:object_r:\w+:s0)', o)[1]
            meta[name, rel] = (u, g, mode.lstrip('0'), label)
    o = dbg(img, ['stat /', 'ea_get / security.selinux'])
    u, g = re.search(r'User:\s+(\d+)\s+Group:\s+(\d+)', o).groups()
    meta[name, ''] = (u, g, re.search(r'Mode:\s+(\d+)', o)[1].lstrip('0'), re.search(r'(u:object_r:\w+:s0)', o)[1])
final = {r: m for (n, r), m in meta.items() if n == 'donor'}
tree = work + '/donor/tree'; added = 0
for (n, r), m in sorted(meta.items()):
    if n != 'target' or not (r == 'lib' or r.startswith('lib/') or r in ('bin/linker', 'bin/crash_dump32')): continue
    if r in final: sys.exit(f'donor already has {r}')
    s, d = f'{work}/target/tree/{r}', f'{tree}/{r}'
    if os.path.islink(s): os.symlink(os.readlink(s), d)
    elif os.path.isdir(s): os.makedirs(d)
    else:
        if open(s, 'rb').read(5) != b'\x7fELF\x01': sys.exit(f'not a 32-bit ELF: {r}')
        shutil.copyfile(s, d)
    final[r] = m; added += 1
for l in links:
    if l.startswith('file='):                       # new contents for a file that exists; owner, mode and label stay
        r, src = l.removeprefix('file=').split(':'); assert os.path.isfile(f'{tree}/{r}') and os.path.getsize(src), r
        shutil.copyfile(src, f'{tree}/{r}'); continue
    r, dest = l.removeprefix('link=').split(':')
    if r in final: sys.exit(f'donor already has {r}')
    os.symlink(dest, f'{tree}/{r}'); final[r] = final['lib64/libutils.so']; added += 1
if os.path.isdir(tree + '/lost+found'): os.rmdir(tree + '/lost+found')
with open(work + '/fs_config', 'w') as c, open(work + '/contexts', 'w') as l:
    for r, (u, g, mode, label) in sorted(final.items()):
        c.write(f'{r} {u} {g} {mode} capabilities=0x0\n')
        l.write(f'/{re.sub(r"([.+*?()\[\]{}^$|])", r"\\\1", r)} {label}\n')
size = sum(os.lstat(os.path.join(b, f)).st_size for b, _, fs in os.walk(tree) for f in fs)
img = work + '/apex_payload.img'
blocks = (size * 12 // 10 + (4 << 20)) // 4096
run('mke2fs', '-O', '^has_journal', '-N', str(len(final) + 16), '-I', '256', '-m', '0', '-t', 'ext4', '-b', '4096', '-M', '/', '-U', '7d1522e1-9dfa-5edb-a43e-98e3a4d20250', '-E', 'hash_seed=7d1522e1-9dfa-5edb-a43e-98e3a4d20250', img, str(blocks))
run('e2fsdroid', '-e', '-T', '1640995200', '-C', work + '/fs_config', '-S', work + '/contexts', '-f', tree, '-a', '/', img)
run('/usr/sbin/resize2fs', '-M', img)
for r in final:   # every path and label must have survived
    if final[r][3] not in dbg(img, [f'ea_get "/{r}" security.selinux']): sys.exit(f'lost in payload: {r}')
with open(img, 'rb') as f:
    f.seek(1024); sb = f.read(1024)
os.truncate(img, struct.unpack_from('<I', sb, 4)[0] * 4096)
key = sec + '/avb/testkey_rsa4096.pem'
with zipfile.ZipFile(donor) as z: salt = hashlib.sha256(z.read('apex_manifest.pb')).hexdigest()
run('avbtool', 'add_hashtree_footer', '--do_not_generate_fec', '--algorithm', 'SHA256_RSA4096', '--hash_algorithm', 'sha256', '--key', key, '--prop', 'apex.key:' + os.path.basename(donor).removesuffix('.apex'), '--salt', salt, '--image', img)
run('avbtool', 'extract_public_key', '--key', key, '--output', work + '/apex_pubkey')
unsigned = work + '/unsigned.apex'
with zipfile.ZipFile(donor) as z, zipfile.ZipFile(unsigned, 'w') as o:
    for i in z.infolist():
        if i.filename.startswith('META-INF/'): continue
        data = open(f'{work}/{i.filename}', 'rb').read() if i.filename in ('apex_payload.img', 'apex_pubkey') else z.read(i)
        n = zipfile.ZipInfo(i.filename, (2009, 1, 1, 0, 0, 0)); n.compress_type = i.compress_type
        o.writestr(n, data)
run('java', '-jar', f'{tools}/signapk.jar', '-a', '4096', '--align-file-size', f'{sec}/aosp_testkey.x509.pem', f'{sec}/aosp_testkey.pk8', unsigned, out)
print(f'{os.path.basename(out)}: {added} entries added, {os.path.getsize(out)} bytes')
