#!/usr/bin/env bash
# Validate requirement-change lanes and rc-* ACS (spec 000).
set -euo pipefail

REPO_ROOT=""
while (($#)); do
  case "$1" in
    --repo-root) REPO_ROOT="$2"; shift 2 ;;
    --help|-h)
      echo "Usage: check_requirement_change_lanes.sh [--repo-root DIR]"
      exit 0
      ;;
    *) echo "error: unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "${REPO_ROOT}" ]]; then
  REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
fi
[[ -n "${REPO_ROOT}" && -d "${REPO_ROOT}" ]] || {
  echo "error: --repo-root is required (or run inside a git repo)" >&2
  exit 2
}
REPO_ROOT="$(cd "${REPO_ROOT}" && pwd)"

PYTHON_BIN="$(command -v python3 || command -v python || true)"
[[ -n "${PYTHON_BIN}" ]] || {
  echo "rc_lanes_check_failed rule=python file=scripts/process/lib/requirement_change_lanes_check.py detail=python3-not-found"
  exit 1
}

if ! command -v tt >/dev/null 2>&1; then
  echo "rc_lanes_check_failed rule=tt file=tt detail=tt-not-found"
  exit 1
fi

CHECK_PY="scripts/process/lib/requirement_change_lanes_check.py"
if [[ ! -f "${REPO_ROOT}/${CHECK_PY}" ]]; then
  echo "rc_lanes_check_failed rule=python file=${CHECK_PY} detail=missing"
  exit 1
fi

TAGS_TMP="$(mktemp "${TMPDIR:-/tmp}/rc-lanes-tags.XXXXXX")"
cleanup() { rm -f "${TAGS_TMP}"; }
trap cleanup EXIT

if ! (
  cd "${REPO_ROOT}"
  tt prompt tags
) >"${TAGS_TMP}" 2>"${TAGS_TMP}.err"; then
  echo "rc_lanes_check_failed rule=tt file=tt detail=tt-prompt-tags-failed"
  cat "${TAGS_TMP}.err" >&2 || true
  exit 1
fi

(
  cd "${REPO_ROOT}"
  "${PYTHON_BIN}" "${CHECK_PY}" --repo-root "${REPO_ROOT}" --tags-output "${TAGS_TMP}"
)
