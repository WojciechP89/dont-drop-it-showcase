#!/usr/bin/env bash
# Run from a fresh checkout on macOS with Python 3 and an internet connection.
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-test}
case "$mode" in
  test|watch|codegen) ;;
  *) echo 'Usage: bash run-qa.sh [test|watch|codegen]' >&2; exit 2 ;;
esac

# Apple's bundled Python can be older than Playwright requires.
# Bootstrap uv locally without changing system Python, PATH or the shell profile.
tool=.qa-tools/bin/uv
if [[ ! -x "$tool" ]]; then
  python3 -m venv .qa-tools
  .qa-tools/bin/python -m pip install --disable-pip-version-check uv==0.13.15
fi
export PLAYWRIGHT_BROWSERS_PATH="$PWD/.qa-tools/browsers"
export UV_PYTHON_INSTALL_DIR="$PWD/.qa-tools/python"
export UV_CACHE_DIR="$PWD/.qa-tools/cache"
runner=("$tool" run --no-project --python 3.12 --with-requirements requirements.txt python)
"${runner[@]}" -m playwright install chromium

if [[ "$mode" == codegen ]]; then
  url=$("${runner[@]}" -c 'from pathlib import Path; print(Path("docs/index.html").resolve().as_uri())')
  exec "${runner[@]}" -m playwright codegen --lang en-US --target python-pytest "$url"
fi

"${runner[@]}" -m unittest -v test_timing
"${runner[@]}" verify_fault.py
options=(--browser chromium --tracing=retain-on-failure --screenshot=only-on-failure)
if [[ "$mode" == watch ]]; then
  options+=(--headed --slowmo 300)
fi
exec "${runner[@]}" -m pytest -v e2e "${options[@]}"
