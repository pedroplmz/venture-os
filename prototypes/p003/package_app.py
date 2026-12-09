"""Build a portable, source-only bundle with the unchanged baseline dependencies."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
PROTOTYPES = ROOT.parent
DEPENDENCIES = ('p002/app.py', 'p002/investigation.py', 'p001/adapter.py', 'p001/engine.py')


def build(destination):
    if destination.resolve().is_relative_to(ROOT):
        raise ValueError('Choose a ZIP destination outside prototypes/p003.')
    files = [PROTOTYPES / dep for dep in DEPENDENCIES]
    files.extend(path for path in sorted(ROOT.rglob('*'))
                 if path.is_file() and '__pycache__' not in path.parts
                 and not path.name.startswith('.') and path.suffix != '.pyc')
    with ZipFile(destination, 'w', compression=ZIP_DEFLATED) as bundle:
        for path in files:
            bundle.write(path, Path('prototypes') / path.relative_to(PROTOTYPES))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('destination', type=Path)
    build(parser.parse_args().destination)
