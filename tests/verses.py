"""Run with python3 tests/verses.py after building dist/."""
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import json
import shutil
import subprocess
from lxml import html

def check():
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    edition = Path('dist/index.html').read_text()
    fixture = Path(__file__).with_suffix('.html').read_text()
    # srcdoc inherits the parent directory, keeping all assets local.
    with TemporaryDirectory() as profile, NamedTemporaryFile(mode='w',dir='dist',suffix='.html') as page:
        page.write(fixture.replace('/* EDITION */',json.dumps(edition).replace('<',r'\u003c')))
        page.flush()
        run = subprocess.run([chrome,'--headless','--user-data-dir='+profile,
                              '--virtual-time-budget=12000','--dump-dom',Path(page.name).as_uri()],
                             capture_output=True, text=True, timeout=90)
        result = html.fromstring(run.stdout).xpath('string(//output)') if run.stdout else ''
        if run.returncode or not result.startswith('Verified '):
            raise RuntimeError(f'Mobile layout check failed: {result} {run.stderr[-600:]}')
        print(result)

if __name__ == '__main__':
    check()
