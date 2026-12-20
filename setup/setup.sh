#!/usr/bin/env bash
# KashemAI Nexus bootstrap installer
# Supports Linux, macOS and Git Bash on Windows. Run from a repository checkout.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd -P)"
cd "$REPO_ROOT"

readonly MIN_PYTHON_MINOR=10

log()  { printf '\033[1;34m[KashemAI]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[KashemAI][WARN]\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m[KashemAI][ERROR]\033[0m %s\n' "$*" >&2; exit 1; }

command -v curl >/dev/null 2>&1 || warn "curl is not installed; it is not needed for a local checkout, but is useful for downloads."

if [[ ! -f "$REPO_ROOT/pyproject.toml" ]]; then
  die "pyproject.toml was not found. Run this script from setup/setup.sh inside a KashemAI repository checkout."
fi

# Select a Python interpreter. Prefer a stable 3.11/3.12 interpreter when available.
PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  for candidate in python3.11 python3.12 python3.10 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  done
fi
[[ -n "$PYTHON_BIN" ]] || die "Python 3.10 or newer is required. Install Python from https://www.python.org/downloads/ and run setup again."

if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
  die "Python 3.10 or newer is required. Found: $($PYTHON_BIN --version 2>&1)"
fi

PY_VERSION="$($PYTHON_BIN -c 'import platform; print(platform.python_version())')"
log "Repository: $REPO_ROOT"
log "Python: $PY_VERSION ($PYTHON_BIN)"

VENV_DIR="$REPO_ROOT/.venv"
if [[ ! -x "$VENV_DIR/bin/python" && ! -x "$VENV_DIR/Scripts/python.exe" ]]; then
  log "Creating virtual environment (.venv)…"
  "$PYTHON_BIN" -m venv "$VENV_DIR" || die "Could not create .venv. Make sure the Python venv component is installed."
fi

if [[ -x "$VENV_DIR/Scripts/python.exe" ]]; then
  VENV_PYTHON="$VENV_DIR/Scripts/python.exe"  # Git Bash / Windows
elif [[ -x "$VENV_DIR/bin/python" ]]; then
  VENV_PYTHON="$VENV_DIR/bin/python"
else
  die "Virtual environment Python executable was not found under $VENV_DIR."
fi

log "Upgrading pip, setuptools and wheel…"
"$VENV_PYTHON" -m pip install --upgrade pip setuptools wheel

log "Installing KashemAI and its declared extras (documents, tests)…"
# torch is declared by pyproject.toml. No pretrained model or model weights are downloaded.
"$VENV_PYTHON" -m pip install -e '.[documents,dev]'

log "Checking imports and PyTorch device availability…"
"$VENV_PYTHON" - <<'PY'
import platform
import sys
import torch
import kashem
print(f"Python: {platform.python_version()}")
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"KashemAI package: {kashem.__file__}")
PY

if [[ "${KASHEM_SKIP_TESTS:-0}" != "1" ]]; then
  log "Compiling Python modules…"
  "$VENV_PYTHON" -m compileall -q kashem
  log "Running automated tests…"
  "$VENV_PYTHON" -m pytest -q
else
  warn "Automated tests were skipped because KASHEM_SKIP_TESTS=1."
fi

cat <<'EOF'

KashemAI dependencies are installed.

Next steps (run from the repository root):
  1. Prepare your own licensed Bengali corpus:
       .venv/bin/kashem-prepare datasets/raw/your_corpus.txt --output datasets/processed/train.txt
     On Windows/Git Bash use:
       .venv/Scripts/kashem-prepare.exe datasets/raw/your_corpus.txt --output datasets/processed/train.txt
  2. Train a tokenizer, then pretrain and SFT using the commands in README_BN.md / TRAINING_GUIDE_BN.md.
  3. Start chat only after BOTH artifacts exist:
       artifacts/tokenizer/kashem_bpe.json
       artifacts/checkpoints/sft/latest.pt
     Then run: kashem-server (or kashem-chat).

Notes:
  - This installer does not download Qwen, other pretrained weights, or a hosted AI API.
  - It does not run a large training job automatically; training time and memory depend on your data/model/hardware.
  - The local server is intended to stay on localhost. Do not expose it publicly without an authenticated reverse-proxy design.
  - Cloudflare Tunnel setup is separate and documented in setup/CLOUDFLARE_BN.md.
EOF
