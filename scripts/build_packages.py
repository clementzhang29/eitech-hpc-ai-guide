"""Build reproducible, allowlisted ZIPs. No credentials, network or HPC execution."""
import argparse
import hashlib
import io
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.1.0'
ORIGINAL = 'eitech-hpc-slurm-original-20261121.zip'
ROOT_FILES = ['README.md', 'AGENTS.md', 'AI_START_HERE.md', 'CLAUDE.md',
              'KNOWLEDGE_BASE.md', 'SECURITY.md', 'CHANGELOG.md', '.gitignore']
DIRS = ['docs', 'references', 'scripts', 'templates', 'skills', 'pytorch', 'records']
SUFFIXES = {'.md', '.py', '.sh', '.sbatch', '.json', '.txt'}
BASE_URL = 'https://github.com/clementzhang29/eitech-hpc-ai-guide/blob/main/downloads/'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_files():
    files = [ROOT / name for name in ROOT_FILES]
    for directory in DIRS:
        files.extend(p for p in (ROOT / directory).rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix in SUFFIXES)
    if any(p.is_symlink() for p in files):
        raise ValueError('Symlink is not permitted in release sources')
    return sorted(files)


def zip_bytes(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if name.endswith(('.sh', '.sbatch')) else 0o644
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(info, content)
    return stream.getvalue()


def inspect_zip(data):
    result = []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        if len(set(archive.namelist())) != len(archive.namelist()):
            raise ValueError('Duplicate ZIP entry')
        for info in archive.infolist():
            path = PurePosixPath(info.filename)
            if path.is_absolute() or '..' in path.parts or '\\' in info.filename:
                raise ValueError('Unsafe ZIP path')
            if stat.S_ISLNK(info.external_attr >> 16) or info.file_size > 2_000_000:
                raise ValueError('Unexpected ZIP entry')
            content = archive.read(info)
            content.decode('utf-8')  # release archives must contain text only
            result.append({'path': info.filename, 'bytes': len(content), 'sha256': sha(content)})
    return result


def build(check=False):
    original = (ROOT / 'downloads' / ORIGINAL).read_bytes()
    source_record = json.loads((ROOT / 'records/original-skill-package.json').read_text())
    if sha(original) != source_record['sha256']:
        raise ValueError('Original user attachment has changed')
    entries = {}
    source_manifest = []
    for path in source_files():
        rel = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        source_manifest.append({'path': rel, 'sha256': sha(data)})
        if path.suffix == '.md':
            # Download links in the offline project point to GitHub, not absent nested ZIPs.
            data = re.sub(r'\]\((?:\.\./)?downloads/([^)]*)\)',
                          lambda m: '](' + BASE_URL + m.group(1) + ')', data.decode()).encode()
        entries['eitech-hpc-ai-guide/' + rel] = data
    skill_entries = {}
    skill_root = ROOT / 'skills/eitech-hpc-slurm'
    for path in skill_root.rglob('*'):
        if path.is_file() and path.suffix in SUFFIXES:
            skill_entries['eitech-hpc-slurm/' + path.relative_to(skill_root).as_posix()] = path.read_bytes()
    for path in (ROOT / 'references').glob('*.md'):
        skill_entries['eitech-hpc-slurm/references/knowledge-base/' + path.name] = path.read_bytes()
    for name in ['clients.md', 'prompts.md', 'glossary.md', 'sources.md', 'value-and-adoption.md']:
        skill_entries['eitech-hpc-slurm/references/knowledge-base/' + name] = (ROOT / 'docs' / name).read_bytes()
    for path in (ROOT / 'pytorch').iterdir():
        if path.is_file() and path.suffix in SUFFIXES:
            skill_entries['eitech-hpc-slurm/references/pytorch/' + path.name] = path.read_bytes()
    packages = {
        ORIGINAL: original,
        f'eitech-hpc-skill-v{VERSION}.zip': zip_bytes(skill_entries),
        f'eitech-hpc-project-v{VERSION}.zip': zip_bytes(entries),
    }
    manifest = {'version': VERSION, 'date': '2026-12-02',
                'original_preserved_byte_for_byte': True, 'source_files': source_manifest,
                'packages': {name: {'sha256': sha(data), 'bytes': len(data), 'files': inspect_zip(data)}
                             for name, data in packages.items()}}
    outputs = dict(packages)
    outputs['package-manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    outputs['SHA256SUMS.txt'] = ''.join(sha(data) + '  ' + name + '\n' for name, data in packages.items()).encode()
    for name, data in outputs.items():
        target = ROOT / 'downloads' / name
        if check:
            if not target.exists() or target.read_bytes() != data:
                raise ValueError('Stale/missing artifact: ' + name + '; rebuild packages')
        elif name != ORIGINAL:
            target.write_bytes(data)
    print(('Verified' if check else 'Built') + ': 3 ZIPs, member checksums and source manifest')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
