"""Build and verify local release archives. Use only the current versioned folder."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
from argparse import ArgumentParser
import subprocess
import re
import shutil
import os

root = Path(__file__).resolve().parents[1]
version = re.search(r'^config/version="([0-9.]+)"', (root/'project.godot').read_text(encoding='utf-8'), re.M)[1]
if not re.fullmatch(r'\d+\.\d+\.\d+',version):
    raise ValueError('Unrecognized project version')
release = 'EpicLegions-' + version
out = root/'交付'/release
dist = out/'EpicLegions'


def digest(path):
    with path.open('rb') as file:
        h = sha256()
        for block in iter(lambda: file.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def members(folder):
    for parent, dirs, files in os.walk(folder, followlinks=False):
        base = Path(parent)
        dirs[:] = sorted(d for d in dirs if d != '__pycache__' and not (base/d).is_symlink() and not (base/d).is_junction())
        for name in sorted(files):
            file = base/name
            if file.is_file() and not file.is_symlink() and not name.endswith(('.pyc','.tmp')):
                yield file


def copy_current(src, target):
    target.parent.mkdir(parents=True,exist_ok=True)
    if src.resolve() != target.resolve():
        shutil.copyfile(src, target)
    if digest(src) != digest(target):
        raise ValueError('Release copy mismatch ' + str(src))


def zip_and_check(suffix, paths):
    archive = out/(release+'-'+suffix+'.zip')
    with ZipFile(archive, 'w', compression=ZIP_DEFLATED, compresslevel=7) as z:
        for p, relative in paths:
            if not p.resolve().is_relative_to(root) or p.is_symlink() or '..' in Path(relative).parts:
                raise ValueError(f'Unexpected input {p}')
            z.write(p, relative)
    with ZipFile(archive) as z:
        if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Damaged or duplicate archive entry')
        for p, relative in paths:
            with z.open(relative) as stream:
                h = sha256()
                for block in iter(lambda: stream.read(1024*1024), b''):
                    h.update(block)
            if digest(p) != h.hexdigest():
                raise ValueError(f'Archive content mismatch {relative}')
        print(archive.name, len(paths), archive.stat().st_size, digest(archive))


def windows(exe):
    program = dist/'EpicLegions.exe'
    copy_current(exe,program)
    guide = dist/'游玩说明.txt'
    copy_current(root/'docs/游玩说明.md',guide)
    terms = dist/'LICENSE'
    copy_current(root/'LICENSE',terms)
    paths = [program,guide,terms]
    for p in members(root/'licenses'):
        if p.name == '.gdignore':
            continue
        target = dist/p.relative_to(root)
        copy_current(p,target)
        paths.append(target)
    zip_and_check('Windows-x64',[(p,p.relative_to(out).as_posix()) for p in paths])


def sources():
    paths = {root/p for p in ['.gitignore','.gitattributes','LICENSE','project.godot','main.tscn','export_presets.cfg','README.md',
                              'build/.gdignore','evidence/.gdignore','交付/.gdignore']}
    for folder in ['art','game','tests','tools','docs','audio','licenses','web','.github/workflows']:
        paths.update(members(root/folder))
    # Include only screenshots and small logs actually linked by the round notes.
    for doc in [p for p in paths if p.suffix == '.md']:
        for href in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
            if href.startswith(('https://','http://','#','mailto:')):
                continue
            file = (doc.parent/href.split('#')[0]).resolve()
            if not file.is_relative_to(root) or not file.exists():
                raise ValueError(f'Broken local link {doc} {href}')
            if file.is_file() and file not in paths:
                if file.suffix not in ('.log','.png') or file.relative_to(root).parts[0] not in ('evidence','build'):
                    raise ValueError(f'Unexpected extra document reference {href}')
                paths.add(file)
    if (root/'.git').exists():
        files = subprocess.check_output(['git','ls-files','-z'],cwd=root).decode('utf-8')
        tracked = {root/p for p in files.split('\0') if p}
        if paths != tracked:
            raise ValueError('Source list differs from Git: ' + str(sorted(paths ^ tracked)[:10]))
    zip_and_check('Godot',[(p,'EpicLegions-Godot/'+p.relative_to(root).as_posix()) for p in sorted(paths)])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('tasks', nargs='+', choices=('win','src','hash'))
    parser.add_argument('--exe',type=Path,default=root/'build/EpicLegions/EpicLegions.exe')
    args = parser.parse_args()
    out.mkdir(parents=True,exist_ok=True)
    ignore = out.parent/'.gdignore'
    if not ignore.exists():
        ignore.touch()
    if 'win' in args.tasks:
        windows(args.exe)
    if 'src' in args.tasks:
        sources()
    if 'hash' in args.tasks:
        files = [out/f'{release}-{suffix}' for suffix in ('Windows-x64.zip','Godot.zip','Gameplay.mp4')]
        sums = [digest(f)+'  '+f.relative_to(out).as_posix() for f in files]
        (out/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n',encoding='utf-8',newline='\n')
        print('Checksums',len(files))


if __name__ == '__main__':
    main()
