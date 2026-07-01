from __future__ import annotations
import shutil, subprocess, sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR = REPO_ROOT / 'figures'
DATA_DIR = REPO_ROOT / 'data' / 'processed'
HELPER_SCRIPTS_DIR = REPO_ROOT / 'scripts' / 'helpers'

def ensure_dir(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

def copy_if_exists(src: Path, dst: Path) -> Path:
    if not src.exists():
        raise FileNotFoundError(f'Missing expected source file: {src}')
    ensure_dir(dst)
    shutil.copy2(src, dst)
    return dst

def run_python(script: Path) -> None:
    subprocess.run([sys.executable, str(script)], check=True)

def message(msg: str) -> None:
    print(f'[figure-wrapper] {msg}')

def require_packaged(name: str) -> None:
    p = FIGURES_DIR / name
    if not p.exists():
        raise FileNotFoundError(p)
    message(f'Retained packaged {name}')
