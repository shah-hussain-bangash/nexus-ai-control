"""Collect bounded facts from the image being scanned; never assign a VEX disposition."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import subprocess


PROBE = r'''
import hashlib,json,os,platform,sqlite3,ssl,stat,subprocess,sys
from pathlib import Path
import _sqlite3,_ssl
import nexus.app

# This is a standalone startup-import profile, not a production request workload.
MAX_FILE_BYTES=32*1024*1024
MAX_HASH_BYTES=128*1024*1024
MAX_PACKAGE_FILES=128
cache={};hashed_bytes=0
roots=('/bin/','/sbin/','/lib/','/lib64/','/usr/bin/','/usr/sbin/','/usr/lib/','/usr/lib64/','/usr/local/bin/','/usr/local/lib/')

def describe(path):
    global hashed_bytes
    result={'path':str(path)}
    try:
        original=Path(path).lstat();resolved=Path(path).resolve(strict=True)
        result.update(resolved_path=str(resolved),is_symlink=stat.S_ISLNK(original.st_mode))
        if not any(str(resolved).startswith(p) for p in roots):
            result['unmeasured_reason']='outside-selected-read-roots';return result
        details=resolved.stat()
        result.update(mode=oct(stat.S_IMODE(details.st_mode)),uid=details.st_uid,gid=details.st_gid,
                      setuid=bool(details.st_mode&stat.S_ISUID),setgid=bool(details.st_mode&stat.S_ISGID),bytes=details.st_size)
        if not stat.S_ISREG(details.st_mode):result['unmeasured_reason']='not-regular';return result
        if str(resolved) in cache:result['sha256']=cache[str(resolved)];return result
        if details.st_size>MAX_FILE_BYTES or hashed_bytes+details.st_size>MAX_HASH_BYTES:
            result['unmeasured_reason']='hash-size-bound';return result
        h=hashlib.sha256()
        with resolved.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
        result['sha256']=cache[str(resolved)]=h.hexdigest();hashed_bytes+=details.st_size
    except (OSError,RuntimeError) as e:result['unmeasured_reason']=type(e).__name__
    return result

status={}
for line in Path('/proc/self/status').read_text().splitlines():
    key,_,value=line.partition(':')
    if key in ('Uid','Gid','Groups','CapInh','CapPrm','CapEff','CapBnd','CapAmb','NoNewPrivs','Seccomp'):status[key]=value.strip()
mapped={}
for line in Path('/proc/self/maps').read_text().splitlines():
    cells=line.split(None,5)
    if len(cells)==6 and cells[5].startswith('/') and '.so' in Path(cells[5]).name:
        mapped.setdefault(cells[5],set()).add(cells[1])
if len(mapped)>128:raise RuntimeError('LOADED_LIBRARY_BOUND_EXCEEDED')
loaded=[]
for path,permissions in sorted(mapped.items()):
    row=describe(path);row['mapping_permissions']=sorted(permissions);loaded.append(row)
packages=[]
for requested in CONFIG['debian_packages']:
    name=requested['name']
    query=subprocess.run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\t${Architecture}\t${db:Status-Status}\n','--',name],capture_output=True,text=True,timeout=10)
    lines=query.stdout.splitlines()
    if query.returncode or len(lines)!=1:raise RuntimeError('PACKAGE_QUERY_FAILED')
    cells=lines[0].split('\t')
    if len(cells)!=6 or cells[0].split(':')[0]!=name or cells[1]!=requested['version'] or cells[5]!='installed':
        raise RuntimeError('PACKAGE_INVENTORY_MISMATCH')
    paths=subprocess.run(['dpkg-query','-L','--',name],capture_output=True,text=True,timeout=10)
    if paths.returncode:raise RuntimeError('PACKAGE_PATH_QUERY_FAILED')
    paths=sorted(set(paths.stdout.splitlines()))
    if len(paths)>10000:raise RuntimeError('PACKAGE_PATH_BOUND_EXCEEDED')
    chosen=[v for v in paths if any(v.startswith(p) for p in roots) and
            (v.startswith(('/bin/','/sbin/','/usr/bin/','/usr/sbin/')) or '.so' in Path(v).name)]
    # Keep currently mapped libraries before potentially numerous gconv/plugin files.
    chosen.sort(key=lambda v:(v not in mapped,not v.startswith(('/bin/','/sbin/','/usr/bin/','/usr/sbin/')),v))
    packages.append({'name':name,'version':cells[1],'binary_package':cells[0],'source_package':cells[2],
                     'source_version':cells[3],'architecture':cells[4],'installed_status':cells[5],
                     'dpkg_path_count':len(paths),'dpkg_path_list_sha256':hashlib.sha256(('\n'.join(paths)+'\n').encode()).hexdigest(),
                     'selected_path_candidates':len(chosen),'selected_path_limit':MAX_PACKAGE_FILES,
                     'selected_paths_truncated':len(chosen)>MAX_PACKAGE_FILES,'selected_files':[describe(v) for v in chosen[:MAX_PACKAGE_FILES]]})
with sqlite3.connect(':memory:') as db:
    options=sorted(row[0] for row in db.execute('pragma compile_options'))
    sqlite_version=db.execute('select sqlite_version()').fetchone()[0]
os_release={}
for line in Path('/etc/os-release').read_text().splitlines():
    key,_,value=line.partition('=')
    if key in ('ID','VERSION_ID','VERSION_CODENAME'):os_release[key]=value.strip('"')
print(json.dumps({'collected':True,'uid':os.getuid(),'gid':os.getgid(),'process_security_status':status,'os_release':os_release,
                  'python':platform.python_version(),'python_compiler_reported':platform.python_compiler(),
                  'openssl':ssl.OPENSSL_VERSION,'sqlite_version':sqlite_version,'sqlite_compile_options':options,
                  'sqlite_module':describe(_sqlite3.__file__),'ssl_module':describe(_ssl.__file__),
                  'startup_loaded_libraries':loaded,'packages':packages,
                  'hash_bounds':{'per_file_bytes':MAX_FILE_BYTES,'total_bytes':MAX_HASH_BYTES,'bytes_hashed':hashed_bytes},
                  'import_profile':'sqlite3/ssl and nexus.app imports in standalone probe; no API server/request workload, FTS5 exploit or privileged utility execution',
                  'scope':'Installed dpkg/source metadata, selected file facts and current probe maps/features only. Truncations/unmeasured reasons explicit. Not absence of vulnerable code, application-input reachability, effective native compiler/header provenance, VEX, risk acceptance or production security posture.'}))
'''


def selection(sbom, scan):
    artifacts = {a['id']: a for a in sbom['artifacts']}
    packages = {}
    unhandled = []
    high = 0
    for match in scan['matches']:
        if match['vulnerability']['severity'] != 'High':
            continue
        high += 1
        row = match['artifact']
        artifact = artifacts[row['id']]
        if any(artifact[k] != row[k] for k in ('name', 'version', 'type')):
            raise ValueError('SCAN_SBOM_IDENTITY_MISMATCH')
        if artifact['type'] != 'deb':
            unhandled.append({'name': row['name'], 'version': row['version'], 'type': row['type'],
                              'advisory': match['vulnerability']['id'], 'reason': 'not-dpkg-scope'})
            continue
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9]+)?', row['name']):
            raise ValueError('INVALID_DEBIAN_PACKAGE_NAME')
        if row['name'] in packages and packages[row['name']] != row['version']:
            raise ValueError('AMBIGUOUS_PACKAGE_VERSION')
        packages[row['name']] = row['version']
    if len(packages) > 128:
        raise ValueError('PACKAGE_SELECTION_BOUND_EXCEEDED')
    return {'debian_packages': [{'name': k, 'version': v} for k, v in sorted(packages.items())],
            'high_match_count': high, 'unhandled_high_matches': unhandled}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True)
    parser.add_argument('--sbom', type=Path, required=True)
    parser.add_argument('--scan', type=Path, required=True)
    parser.add_argument('--source-revision', required=True)
    parser.add_argument('--source-tree', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output receipt')
    if not all(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', v) for v in (args.source_revision, args.source_tree)):
        parser.error('Expected immutable Git source identities')
    raw = {}
    for name, path in [('sbom', args.sbom), ('scan', args.scan)]:
        if path.stat().st_size > 32 * 1024 * 1024:
            raise SystemExit('Inventory input exceeds collection bound')
        raw[name] = path.read_bytes()
    sbom, scan = json.loads(raw['sbom']), json.loads(raw['scan'])
    selected = selection(sbom, scan)
    inspected = json.loads(subprocess.check_output(
        ['docker', 'image', 'inspect', args.image], text=True, timeout=15))[0]
    image_id = inspected['Id']
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', image_id):
        raise SystemExit('Unrecognized immutable image identity')
    metadata = sbom.get('source', {}).get('metadata', {})
    identities = {metadata.get('imageID'), metadata.get('manifestDigest')}
    identities.update(v.rsplit('@', 1)[-1] for v in metadata.get('repoDigests', []) if isinstance(v, str))
    if image_id not in identities:
        raise SystemExit('SBOM image identity does not bind the inspected image; no probe started')
    token = secrets.token_hex(16)
    container = 'nexus-applicability-' + token
    profile = ['--network', 'none', '--read-only', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
               '--tmpfs', '/tmp:rw,noexec,nosuid,size=32m', '--memory', '512m', '--cpus', '1']
    config = json.dumps(selected, sort_keys=True, separators=(',', ':'))
    program = 'import json\nCONFIG=json.loads(' + repr(config) + ')\n' + PROBE
    timed_out = False
    try:
        try:
            result = subprocess.run(['docker', 'run', '--rm', '--name', container,
                '--label', 'io.nexus.verification=' + token, '-i', *profile,
                '--entrypoint', 'python', image_id, '-B', '-'], input=program,
                capture_output=True, encoding='utf-8', errors='replace', timeout=120)
        except subprocess.TimeoutExpired:
            timed_out = True
    finally:
        state = subprocess.run(['docker', 'container', 'inspect', container, '--format', '{{json .Config.Labels}}'],
                               capture_output=True, encoding='utf-8', errors='replace', timeout=10)
        if state.returncode == 0:
            if json.loads(state.stdout).get('io.nexus.verification') != token:
                raise SystemExit('Probe ownership not confirmed; nothing removed and no collection receipt written')
            removed = subprocess.run(['docker', 'container', 'rm', '--force', container], capture_output=True, timeout=15)
            if removed.returncode:
                raise SystemExit('Owned probe cleanup failed; no collection receipt written')
        elif state.returncode != 1 or 'No such container' not in state.stderr:
            raise SystemExit('Probe cleanup unverified; no collection receipt written')
    if timed_out:
        raise SystemExit('Probe exceeded120 seconds; owned cleanup verified; no collection receipt written')
    if result.returncode:
        raise SystemExit('Probe failed, exit=' + str(result.returncode) + '; stdout/stderr withheld; no collection receipt written')
    report = json.loads(result.stdout.strip().splitlines()[-1])
    if not report.get('collected') or report.get('uid') != 10001:
        raise SystemExit('Incomplete or unexpected image-user collection; no receipt written')
    expected = {(p['name'], p['version']) for p in selected['debian_packages']}
    if len(report['packages']) != len(expected) or {(p['name'], p['version']) for p in report['packages']} != expected:
        raise SystemExit('Runtime package selection mismatch; no receipt written')
    report.update(format='nexus-image-applicability-facts-v1', source_revision=args.source_revision,
                  source_tree=args.source_tree, docker_inspect_id=image_id,
                  image_declared_user=inspected.get('Config', {}).get('User'),
                  sbom_inventory_identity={k: sbom.get('source', {}).get('metadata', {}).get(k)
                                           for k in ('imageID', 'manifestDigest', 'repoDigests')},
                  sbom_sha256=hashlib.sha256(raw['sbom']).hexdigest(), scan_sha256=hashlib.sha256(raw['scan']).hexdigest(),
                  probe_sha256=hashlib.sha256(PROBE.encode()).hexdigest(),
                  selection_sha256=hashlib.sha256(config.encode()).hexdigest(), selection=selected,
                  probe_container_profile=profile, owned_container_cleanup_verified=True,
                  disposition='OPEN: collected facts only; independent applicability and risk review pending',
                  context_scope='Process capabilities/security settings are imposed by this CI probe profile; not image-inherent or production deployment guarantees')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'collected': True, 'image_id': image_id, 'packages': len(expected),
                      'high_matches': selected['high_match_count'], 'disposition': report['disposition']}))


if __name__ == '__main__':
    main()
