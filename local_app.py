"""Local SourceWatch setup and launcher. Uses only Python's standard library."""
import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / 'backend'
FRONTEND = ROOT / 'frontend'
PYTHON = BACKEND / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def run(args, cwd=ROOT):
    subprocess.run([str(arg) for arg in args], cwd=cwd, check=True)


def get_json(url):
    with HTTP.open(url, timeout=3) as response:
        return json.load(response)


def tesseract_path():
    return shutil.which('tesseract') or (r'C:\Program Files\Tesseract-OCR\tesseract.exe' if Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe').is_file() else None)


def check_components():
    problems = []
    try:
        settings_path=BACKEND/'local-settings.json'
        settings=json.loads(settings_path.read_text(encoding='utf-8')) if settings_path.exists() else {}
        if settings.get('provider')=='openai':
            print('[INFO] Configured OpenAI-compatible provider; use Test connection in Settings.')
            models=[{'name':settings.get('model','configured model')}]
            tags={'models':models}
        else:
            tags = get_json(settings.get('endpoint','http://127.0.0.1:11434').rstrip('/')+'/api/tags')
        models = tags.get('models', [])
        if models:
            print('[OK] Ollama model: ' + models[0]['name'])
        else:
            problems.append('Install a local model: ollama pull qwen2.5:7b (about 4.7 GB).')
    except (OSError, ValueError, KeyError):
        problems.append('Start the Ollama desktop app, or run: ollama serve. Then install a model with: ollama pull qwen2.5:7b')
    executable = tesseract_path()
    if not executable:
        problems.append('Install Tesseract OCR with English language data, then add tesseract to PATH (Windows also supports C:\\Program Files\\Tesseract-OCR).')
    else:
        try:
            result = subprocess.run([executable, '--list-langs'], capture_output=True, text=True, timeout=10, check=True)
            if 'eng' not in result.stdout.split():
                problems.append('Tesseract is installed but English language data (eng.traineddata) is missing.')
            else:
                print('[OK] Tesseract with English OCR data')
        except (OSError, subprocess.SubprocessError):
            problems.append('Tesseract could not run. Repair its installation and English language data.')
    return problems


def needs_build():
    index = FRONTEND / 'dist/index.html'
    if not index.is_file() or not (FRONTEND / 'dist/legacy.html').is_file():
        return True
    inputs = [FRONTEND / name for name in ['package.json', 'package-lock.json', 'vite.config.js', 'index.html', 'legacy.html']]
    inputs.extend(path for path in (FRONTEND / 'src').rglob('*') if path.is_file())
    return any(path.stat().st_mtime > index.stat().st_mtime for path in inputs)


def prepare(setup):
    if sys.version_info < (3, 11):
        raise RuntimeError('Python 3.11 or newer is required.')
    npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
    node = shutil.which('node')
    if not node or not npm:
        raise RuntimeError('Install Node.js LTS, including npm, and reopen this launcher.')
    version = subprocess.check_output([node, '--version'], text=True).strip()
    if int(version.lstrip('v').split('.')[0]) < 20:
        raise RuntimeError('Node.js 20 or newer is required. Install Node.js LTS.')
    print('[OK] Python, Node.js and npm found')
    if not PYTHON.is_file():
        if not setup:
            raise RuntimeError('Run Setup SourceWatch.cmd first, or: python local_app.py --setup')
        run([sys.executable, '-m', 'venv', BACKEND / '.venv'])
    result = subprocess.run([str(PYTHON), '-c', 'import fastapi, uvicorn, pymupdf, multipart, httpx'], capture_output=True)
    if result.returncode:
        if not setup:
            raise RuntimeError('Backend dependencies are missing or the virtual environment is broken. Run Setup SourceWatch.cmd.')
        run([PYTHON, '-m', 'pip', 'install', '-r', BACKEND / 'requirements.txt'])
    print('[OK] Backend virtual environment and dependencies')
    if not (FRONTEND / 'node_modules/vite/bin/vite.js').is_file():
        if not setup:
            raise RuntimeError('Frontend dependencies are missing. Run Setup SourceWatch.cmd.')
        run([npm, 'ci'], FRONTEND)
    if needs_build():
        if not setup:
            raise RuntimeError('Frontend needs building. Run Setup SourceWatch.cmd.')
        run([npm, 'run', 'build'], FRONTEND)
    print('[OK] Frontend build')
    if setup:
        from package_local import build_download
        build_download()


def launch(port, open_browser):
    url = f'http://127.0.0.1:{port}'
    with socket.socket() as sock:
        try:
            sock.bind(('127.0.0.1', port))
        except OSError as exc:
            raise RuntimeError(f'Port {port} is in use. Close the previous launcher or use --port with another port.') from exc
    process = subprocess.Popen([str(PYTHON), '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', str(port)], cwd=BACKEND)
    try:
        for _ in range(60):
            if process.poll() is not None:
                raise RuntimeError('The local server stopped during startup. See the error above.')
            try:
                if get_json(url + '/api/health').get('status') == 'ok':
                    break
            except (OSError, ValueError):
                pass
            time.sleep(0.5)
        else:
            raise RuntimeError('Server startup timed out.')
        print(f'\nSourceWatch is running: {url}\nKeep this window open. Press Ctrl+C to stop.\n', flush=True)
        if open_browser:
            webbrowser.open(url)
        process.wait()
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--setup', action='store_true', help='Install missing dependencies and build the frontend')
    parser.add_argument('--check', action='store_true', help='Check setup, then exit without launching')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('--port must be between 1024 and 65535')
    try:
        prepare(args.setup)
        problems = check_components()
        if problems:
            print('\nSetup needs attention:')
            for problem in problems:
                print(' - ' + problem)
            if args.check:
                return 1
            print('The app will open. Configure AI in Settings; unavailable components disable their features.')
        else:
            print('[OK] Local setup ready')
        if not args.check:
            launch(args.port, not args.no_browser)
        return 0
    except KeyboardInterrupt:
        print('\nSourceWatch stopped.')
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print('\nCould not start SourceWatch: ' + str(exc))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
