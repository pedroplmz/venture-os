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
    files.extend(ROOT / name for name in (
        'README.md', 'P003.1.md', 'workspace_server.py', 'profile_data.py', 'analysis.py',
        'batch.py', 'dev/request.json', 'web/index.html', 'web/style.css', 'web/app.js', 'web/report.js',
        'samples/invoices.csv', 'samples/payments.csv', 'samples/events.csv',
    ))
    files.append(ROOT / 'START.md')
    files.extend(sorted((ROOT / 'samples/routing').glob('*.csv')))
    files.extend(sorted((ROOT / 'evidence').glob('*.png')))
    with ZipFile(destination, 'w', compression=ZIP_DEFLATED) as bundle:
        bundle.write(ROOT / 'Open Ledgerdesk.cmd', 'Open Ledgerdesk.cmd')
        for path in files:
            bundle.write(path, 'START.md' if path == ROOT / 'START.md' else Path('prototypes') / path.relative_to(PROTOTYPES))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('destination', type=Path)
    build(parser.parse_args().destination)
