set -euo pipefail
cd "$(dirname "$0")/.."

_pre_home="${CHOREGRAPHE_HOME:-}"
if [ -f .env ]; then
    set -a; . ./.env; set +a
fi
[ -n "$_pre_home" ] && CHOREGRAPHE_HOME="$_pre_home"
true

PY3="${PY3:-python3}"
VENV="${VENV:-.venv}"

echo "==> planner venv (${PY3})"
if "${PY3}" -c "import ensurepip" 2>/dev/null; then
    "${PY3}" -m venv "${VENV}"
    "${VENV}/bin/pip" install --quiet --upgrade pip
    "${VENV}/bin/pip" install --quiet -r requirements-planner.txt
elif command -v uv >/dev/null 2>&1; then
    uv venv --quiet --allow-existing --python "$(command -v "${PY3}")" "${VENV}"
    uv pip install --quiet --python "${VENV}/bin/python" -r requirements-planner.txt
else
    ver="$("${PY3}" -c 'import sys;print("%d.%d"%sys.version_info[:2])')"
    cat >&2 <<MSG
!! ${PY3} cannot create venvs (ensurepip missing) and uv is not installed.
   Either:  sudo apt install python${ver}-venv
   or:      curl -LsSf https://astral.sh/uv/install.sh | sh
MSG
    exit 1
fi
echo "    $("${VENV}/bin/python" --version 2>&1) in ${VENV}"
grep -vE '^\s*(#|$)' requirements-planner.txt | sed 's/^/    + /'

echo
echo "==> robot interpreter (Python 2.7 + NAOqi)"
PY2=""
for cand in "${PY2_NAOQI:-}" "${CHOREGRAPHE_HOME:+${CHOREGRAPHE_HOME}/bin/python2}" "$(command -v python2.7 || true)"; do
    [ -n "$cand" ] && [ -x "$cand" ] || continue
    if echo "import naoqi" | "$cand" - >/dev/null 2>&1; then
        PY2="$cand"
        break
    fi
done
if [ -z "$PY2" ]; then
    cat >&2 <<'MSG'
!! no Python 2.7 that can import naoqi.
   Set CHOREGRAPHE_HOME in .env to the extracted Choregraphe folder
   (it ships bin/python2 with NAOqi), or set PY2_NAOQI to such an interpreter.
MSG
    exit 1
fi
ln -sfn "$PY2" "${VENV}/bin/python2"
echo "    ${VENV}/bin/python2 -> ${PY2}"
echo "    Python $(echo 'import sys; print sys.version.split()[0]' | "${VENV}/bin/python2" - 2>/dev/null)"
