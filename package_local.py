"""Build a clean, portable source bundle without local data or credentials."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/'release/sourcewatch-local.zip'


def bundle_files():
    roots=['frontend/src','frontend/dist','frontend/tests','backend/app','backend/tests','backend/demo','tests']
    for directory in roots:
        for path in (ROOT/directory).rglob('*'):
            if path.is_file() and not any(part in {'__pycache__','node_modules','.venv','venv'} for part in path.relative_to(ROOT).parts) and path.suffix.lower() not in {'.pyc','.db','.sqlite','.sqlite3'}:
                yield path
    for filename in ['local_app.py','package_local.py','Start SourceWatch.cmd','Setup SourceWatch.cmd','README.md','DEMO.md','STATUS.md','frontend/package.json','frontend/package-lock.json','frontend/vite.config.js','frontend/index.html','frontend/legacy.html','frontend/README.md','backend/README.md','backend/requirements.txt']:
        yield ROOT/filename


def build_download():
    ARCHIVE.parent.mkdir(exist_ok=True)
    temporary=ARCHIVE.with_suffix('.tmp')
    with ZipFile(temporary,'w',ZIP_DEFLATED) as bundle:
        for path in sorted(set(bundle_files())):
            bundle.write(path, 'SourceWatch/'+path.relative_to(ROOT).as_posix())
    temporary.replace(ARCHIVE)
    print('Download ready: release/sourcewatch-local.zip')
    return ARCHIVE

if __name__=='__main__': build_download()
