"""Read-only local packaging checks; never contacts HPC or submits jobs."""
import ast
import re
import subprocess
import zipfile
from build_packages import inspect_zip
from pathlib import Path

root = Path(__file__).resolve().parents[1]
errors = []
count = 0
for path in sorted(root.rglob('*')):
    if not path.is_file() or any(x in path.parts for x in ('.git', '__pycache__', '.agents', '.claude', '.codebuddy')):
        continue
    count += 1
    if path.stat().st_size > 1024 * 1024:
        errors.append(f'{path.relative_to(root)}: unexpected large file')
        continue
    if path.suffix == '.zip':
        inspect_zip(path.read_bytes())
        with zipfile.ZipFile(path) as archive:
            text = '\n'.join(archive.read(n).decode('utf-8') for n in archive.namelist())
    else:
        text = path.read_text(encoding='utf-8')
    if path.suffix in {'.sh', '.sbatch'}:
        check = subprocess.run(['bash', '-n', str(path)], capture_output=True, text=True)
        if check.returncode:
            errors.append(f'{path.relative_to(root)}: shell syntax failure')
    if path.suffix == '.py':
        ast.parse(text, filename=str(path))
    if path.suffix == '.md':
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' in target or target.startswith('#'):
                continue
            if not (path.parent / target.split('#')[0]).exists():
                errors.append(f'{path.relative_to(root)}: broken relative link {target}')
    patterns = [r'-----BEGIN [A-Z ]*PRIVATE KEY-----', r'gh[pousr]_[A-Za-z0-9]{30,}',
                r'github_pat_[A-Za-z0-9_]{30,}', r'AKIA[0-9A-Z]{16}']
    if any(re.search(p, text) for p in patterns):
        errors.append(f'{path.relative_to(root)}: possible credential (value not displayed)')

skill = (root / 'skills/eitech-hpc-slurm/SKILL.md').read_text()
if not skill.startswith('---\nname: eitech-hpc-slurm\ndescription:'):
    errors.append('Skill frontmatter invalid')
for source, copy in [('scripts/inspect_cluster.sh', 'skills/eitech-hpc-slurm/scripts/inspect_cluster.sh'),
                     ('templates/single-process.sbatch', 'skills/eitech-hpc-slurm/assets/single-process.sbatch')]:
    if (root / source).read_bytes() != (root / copy).read_bytes():
        errors.append(f'Duplicated helper differs: {source}')
print(f'Checked {count} files; {len(errors)} errors. No cluster jobs submitted.')
for error in errors:
    print(error)
raise SystemExit(bool(errors))
