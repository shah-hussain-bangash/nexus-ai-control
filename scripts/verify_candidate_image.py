"""Build and verify the experimental image using only tracked, disposable source/data."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
RECIPE = 'infra/candidates/ubuntu2604.Dockerfile'
NATIVE_COLLECTOR = (ROOT / 'scripts/native_artifacts.py').read_text(encoding='utf-8')
PROBE = NATIVE_COLLECTOR + r'''
import hashlib,importlib.util,importlib.metadata as md,io,json,math,os,platform,re,shutil,sqlite3,ssl,subprocess,sys,tempfile,zipfile
from pathlib import Path
import numpy as np,pypdfium2 as pdfium
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from nexus.recovery_drill import run_drill
from nexus.extract_worker import docx_file,ExtractError
checks=[]
def check(name,value):
 checks.append({'name':name,'passed':bool(value)})
 if not value:raise RuntimeError(name)
requirements=Path('/app/backend/requirements.txt').read_bytes()
check('requirements_source_hash',hashlib.sha256(requirements).hexdigest()==EXPECTED_REQUIREMENTS_SHA256)
expected={}
for line in requirements.decode().splitlines():
 line=line.strip()
 if not line or line.startswith('#'):continue
 m=re.fullmatch(r'([A-Za-z0-9_.-]+)(?:\[[^]]+\])?==([^\s;]+)',line)
 if not m:raise RuntimeError('Unpinned direct requirement')
 expected[m[1]]=m[2]
for name in ['pip','setuptools']:
 check(name+'_module_absent',importlib.util.find_spec(name) is None)
 try:md.version(name);absent=False
 except md.PackageNotFoundError:absent=True
 check(name+'_distribution_absent',absent)
check('pip_executables_absent',all(shutil.which(n) is None for n in ['pip','pip3','pip3.14']))
for name in ['python3-venv','python3.14-venv','python3-pip-whl','python3-setuptools-whl']:
 r=subprocess.run(['dpkg-query','-W','-f='+chr(36)+'{db:Status-Status}',name],capture_output=True,text=True,check=False)
 check(name+'_not_installed',not(r.returncode==0 and r.stdout.strip()=='installed'))
check('venv_interpreter_active',sys.prefix=='/opt/nexus-venv')
versions={name:md.version(name) for name in expected}
check('direct_application_pins_match',versions==expected)
check('nonroot_uid',os.getuid()==10001)
check('no_packaged_bootstrap_wheels',not list(Path('/usr/share/python-wheels').glob('*.whl')))
check('node_test_tool_absent',shutil.which('node') is None)
check('unused_pebble_daemon_absent',not Path('/usr/bin/pebble').exists() and shutil.which('pebble') is None)
native_artifacts=collect_native_artifacts()
check('selected_native_artifact_manifest_complete',
      {p['name'] for p in native_artifacts['packages']}==set(SELECTED_NATIVE_DISTRIBUTIONS))
with tempfile.TemporaryDirectory(prefix='candidate-native-recovery-') as folder:
 root=Path(folder)
 body='<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>synthetic-docx-safe</w:t></w:r></w:p></w:body></w:document>'
 docx=root/'synthetic.docx'
 with zipfile.ZipFile(docx,'w') as archive:archive.writestr('word/document.xml',body.encode('utf-8'))
 check('docx_supported_utf8_extracts',docx_file(docx,root,{'mode':'auto'})[0]=='synthetic-docx-safe')
 for encoding,declaration in [('utf-16-le','UTF-16LE'),('utf-16-be','UTF-16BE')]:
  xml='<?xml version="1.0" encoding="'+declaration+'"?><!DOCTYPE w:document [<!ATTLIST w:t sample CDATA "synthetic">]>'+body
  with zipfile.ZipFile(docx,'w') as archive:archive.writestr('word/document.xml',xml.encode(encoding))
  rejected=False
  try:docx_file(docx,root,{'mode':'auto'})
  except ExtractError as error:rejected=str(error)=='DOCX_XML_REJECTED'
  check('docx_encoded_dtd_rejected_'+encoding,rejected)
 check('numpy_native_linear_algebra',math.isclose(float(np.linalg.norm(np.eye(2))),math.sqrt(2)))
 document=pdfium.PdfDocument.new();page=document.new_page(120,80);file=root/'synthetic.pdf'
 document.save(file);page.close();document.close()
 reopened=pdfium.PdfDocument(file);page=reopened[0];bitmap=page.render(scale=1);picture=bitmap.to_pil()
 check('pdfium_and_pillow_render',len(reopened)==1 and picture.size==(120,80))
 picture.close();bitmap.close();page.close();reopened.close()
 cipher=AESGCM(AESGCM.generate_key(bit_length=256));nonce=os.urandom(12)
 check('cryptography_authenticated_roundtrip',cipher.decrypt(nonce,cipher.encrypt(nonce,b'synthetic',b'candidate'),b'candidate')==b'synthetic')
 recovery=run_drill(root/'recovery')
 check('existing_encrypted_recovery_drill',recovery['passed'])
print(json.dumps({'passed':True,'checks':checks,'application_versions':versions,'python':platform.python_version(),
 'openssl':ssl.OPENSSL_VERSION,'sqlite':sqlite3.sqlite_version,'recovery':recovery,'native_artifacts':native_artifacts,
 'scope':'Actual minimal candidate image modules/libraries, synthetic native operations and encrypted SQLite recovery/API only. No customer records, external provider or production acceptance.'}))
'''


def execute(args, *, timeout=180, stdin=None, env=None):
    return subprocess.run(args, cwd=ROOT, stdin=stdin, capture_output=True,
                          encoding='utf-8', errors='replace', timeout=timeout, env=env)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan_summary(sbom, scan):
    if not any(p['type'] == 'python' and p['name'].lower() == 'fastapi' for p in sbom['artifacts']):
        raise RuntimeError('APPLICATION_INVENTORY_MISSING')
    if not any(p['type'] == 'deb' and p['name'] == 'python3.14' for p in sbom['artifacts']):
        raise RuntimeError('OS_INVENTORY_MISSING')
    counts = Counter(m['vulnerability']['severity'] for m in scan['matches'])
    return {'packages': len(sbom['artifacts']), 'matches_by_severity': dict(sorted(counts.items())),
            'critical_gate_passed': counts['Critical'] == 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--syft', default='syft')
    parser.add_argument('--grype', default='grype')
    args = parser.parse_args()
    if args.output_dir.exists():
        parser.error('Choose a new evidence directory; existing evidence is preserved')
    output = args.output_dir.resolve()
    output.mkdir(parents=True)
    started = time.monotonic()
    nonce = secrets.token_hex(16)
    image = 'nexus-candidate-ci:' + nonce
    container = 'nexus-candidate-ci-' + nonce
    label = 'io.nexus.candidate-ci'
    phase = 'source'
    failure = None
    built = False
    image_id = None
    container_clean = False
    image_clean = False
    stages = {}
    receipt = {'candidate': 'ubuntu2604-assessment', 'adoption': 'HOLD',
               'scope': 'Experimental image verification; no merge, adoption, deployment or risk acceptance.',
               'verifier_sha256': digest(Path(__file__)),
               'native_collector_sha256': digest(ROOT / 'scripts/native_artifacts.py')}

    def log(name, result):
        (output / (name + '.private.log')).write_text(result.stdout + result.stderr, encoding='utf-8')

    def require(value, reason):
        if not value:
            raise RuntimeError(reason)

    try:
        status = execute(['git', 'status', '--porcelain', '--untracked-files=no'])
        require(status.returncode == 0 and not status.stdout.strip(), 'TRACKED_SOURCE_NOT_CLEAN')
        revision = execute(['git', 'rev-parse', 'HEAD']); revision.check_returncode()
        tree = execute(['git', 'rev-parse', 'HEAD^{tree}']); tree.check_returncode()
        receipt.update(source_revision=revision.stdout.strip(), source_tree=tree.stdout.strip(),
                       candidate_dockerfile_sha256=digest(ROOT / RECIPE),
                       requirements_sha256=digest(ROOT / 'backend/requirements.txt'))
        existing = execute(['docker', 'image', 'inspect', image])
        require(existing.returncode != 0 and 'no such' in existing.stderr.lower(), 'FRESH_IMAGE_TAG_REQUIRED')
        phase = 'build'
        with tempfile.TemporaryDirectory(prefix='nexus-candidate-source-') as directory:
            archive = Path(directory) / 'source.tar'
            archived = execute(['git', 'archive', '--format=tar', '--output=' + str(archive), 'HEAD'])
            archived.check_returncode()
            receipt['source_archive_sha256'] = digest(archive)
            # Archive contains tracked HEAD only; no runtime DB, untracked files or private settings.
            with archive.open('rb') as stream:
                result = execute(['docker', 'build', '--pull', '--tag', image,
                                  '--label', label + '=' + nonce,
                                  '--build-arg', 'NEXUS_SOURCE_REVISION=' + receipt['source_revision'],
                                  '--file', RECIPE, '-'], timeout=900, stdin=stream)
            log('build', result)
            require(result.returncode == 0, 'CANDIDATE_BUILD_FAILED')
        built = True
        info = execute(['docker', 'image', 'inspect', image]); info.check_returncode()
        metadata = json.loads(info.stdout)[0]
        image_id = metadata['Id']
        labels = metadata['Config']['Labels']
        require(labels.get(label) == nonce and labels.get('org.opencontainers.image.revision') == receipt['source_revision'], 'IMAGE_SOURCE_LABEL_MISMATCH')
        receipt.update(local_image_id=image_id, platform=metadata['Os'] + '/' + metadata['Architecture'])
        stages['build'] = True
        phase = 'governed_api'
        result = execute([sys.executable, str(ROOT / 'scripts/verify_governed_image.py'),
                          '--image', image_id, '--output', str(output / 'governed-image-acceptance.json')])
        log('governed-api', result)
        require(result.returncode == 0, 'GOVERNED_IMAGE_PROBE_FAILED')
        stages['governed_api'] = True
        phase = 'runtime_native_recovery'
        code = 'EXPECTED_REQUIREMENTS_SHA256=' + repr(receipt['requirements_sha256']) + '\n' + PROBE
        result = execute(['docker', 'run', '--name', container, '--label', label + '=' + nonce,
                          '--network', 'none', '--read-only', '--cap-drop', 'ALL',
                          '--security-opt', 'no-new-privileges', '--memory', '1g', '--cpus', '1',
                          '--pids-limit', '128', '--tmpfs', '/tmp:rw,noexec,nosuid,size=256m',
                          '--entrypoint', 'python', image_id, '-c', code], timeout=240)
        log('runtime-native-recovery', result)
        require(result.returncode == 0, 'RUNTIME_NATIVE_RECOVERY_FAILED')
        data = json.loads(result.stdout.strip().splitlines()[-1])
        require(data['passed'] and all(c['passed'] for c in data['checks']), 'PROBE_NOT_PASSED')
        (output / 'runtime-native-recovery.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        stages['runtime_native_recovery'] = True
        phase = 'inventory_and_scan'
        # Explicit empty config and cleared tool-specific env: no user suppressions/VEX inputs.
        config = output / 'scan-config.json'; config.write_text('{}\n', encoding='utf-8')
        env = {k: v for k, v in os.environ.items() if not k.startswith(('SYFT_', 'GRYPE_'))}
        env['GRYPE_DB_CACHE_DIR'] = str(output / 'private-scan-cache')
        result = execute([args.syft, '--config', str(config), 'docker:' + image_id,
                          '-o', 'json=' + str(output / 'sbom.syft.json')], timeout=240, env=env)
        log('syft', result); require(result.returncode == 0, 'CANDIDATE_INVENTORY_FAILED')
        result = execute([args.grype, '--config', str(config), 'sbom:' + str(output / 'sbom.syft.json'), '-o', 'json'], timeout=240, env=env)
        log('grype', result); require(result.returncode == 0, 'CANDIDATE_SCAN_FAILED')
        scan = json.loads(result.stdout)
        (output / 'vulnerabilities.json').write_text(result.stdout, encoding='utf-8')
        sbom = json.loads((output / 'sbom.syft.json').read_text(encoding='utf-8'))
        summary = scan_summary(sbom, scan)
        receipt.update(**summary,
                       scan_policy='Fail on Critical; retain all other findings without organizational acceptance.',
                       sbom_sha256=digest(output / 'sbom.syft.json'),
                       scan_sha256=digest(output / 'vulnerabilities.json'),
                       inventory_tool={k: sbom['descriptor'].get(k) for k in ['name', 'version']},
                       scanner={k: scan['descriptor'].get(k) for k in ['name', 'version']},
                       scanner_database=scan['descriptor'].get('db', {}).get('status', {}),
                       inventory_identity={k: sbom.get('source', {}).get('metadata', {}).get(k)
                                           for k in ['imageID', 'manifestDigest', 'repoDigests']},
                       suppression_inputs=False)
        require(receipt['critical_gate_passed'], 'CRITICAL_FINDINGS_RETAINED_GATE_FAILED')
        stages['inventory_and_scan'] = True
    except Exception as error:
        failure = {'phase': phase, 'type': type(error).__name__}
        (output / 'failure.private.log').write_text(str(error), encoding='utf-8')
    finally:
        # Only resources with this invocation's random label may be removed.
        try:
            found = execute(['docker', 'container', 'inspect', container])
            if found.returncode == 0:
                value = json.loads(found.stdout)[0]
                require(value['Config']['Labels'].get(label) == nonce, 'CONTAINER_OWNERSHIP_UNVERIFIED')
                removed = execute(['docker', 'container', 'rm', '--force', container]); removed.check_returncode()
                absent = execute(['docker', 'container', 'inspect', container])
                container_clean = absent.returncode != 0 and 'no such' in absent.stderr.lower()
            else:
                container_clean = 'no such' in found.stderr.lower()
            found = execute(['docker', 'image', 'inspect', image])
            if found.returncode == 0:
                value = json.loads(found.stdout)[0]
                require(value['Config']['Labels'].get(label) == nonce, 'IMAGE_OWNERSHIP_UNVERIFIED')
                if image_id is not None:
                    require(value['Id'] == image_id, 'IMAGE_ID_CHANGED')
                removed = execute(['docker', 'image', 'rm', image]); removed.check_returncode()
                absent = execute(['docker', 'image', 'inspect', image])
                image_clean = absent.returncode != 0 and 'no such' in absent.stderr.lower()
            else:
                image_clean = not built and 'no such' in found.stderr.lower()
        except Exception:
            failure = failure or {'phase': 'cleanup', 'type': 'OWNED_CLEANUP_UNVERIFIED'}
    receipt.update(passed=failure is None and len(stages) == 4 and container_clean and image_clean,
                   stages=stages, failure=failure, owned_container_cleanup_verified=container_clean,
                   owned_image_tag_cleanup_verified=image_clean,
                   elapsed_seconds=round(time.monotonic() - started, 3))
    (output / 'candidate-build-evidence.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: receipt.get(k) for k in ['passed', 'source_revision', 'local_image_id', 'stages', 'failure', 'matches_by_severity', 'owned_container_cleanup_verified', 'owned_image_tag_cleanup_verified']}))
    return 0 if receipt['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
