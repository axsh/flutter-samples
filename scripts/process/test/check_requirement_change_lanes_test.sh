#!/usr/bin/env bash
# Self-test for check_requirement_change_lanes.sh (spec 000 scenario 2).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROCESS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
REPO_ROOT="$(cd "${PROCESS_DIR}/../.." && pwd)"
CHECK="${PROCESS_DIR}/check_requirement_change_lanes.sh"
PY="${PROCESS_DIR}/lib/requirement_change_lanes_check.py"
PYTHON_BIN="$(command -v python3 || command -v python)"

pass() { echo "PASS: $*"; }
fail() { echo "FAIL: $*" >&2; exit 1; }

echo "== requirement-change lanes check self-test =="

out="$("${CHECK}" --repo-root "${REPO_ROOT}" 2>&1)" || fail "healthy check failed: ${out}"
grep -q 'rc_lanes_check_ok' <<<"${out}" || fail "healthy missing ok line: ${out}"
pass "healthy repository"

workdir="$(mktemp -d "${REPO_ROOT}/tmp/rc-lanes-test.XXXXXX")"
cleanup() { rm -rf "${workdir}"; }
trap cleanup EXIT

TAGS_FIXTURE="${workdir}/tags.txt"
cat >"${TAGS_FIXTURE}" <<'EOF'
ACS selection tags (implicit baseline when frontmatter omits tags):
- baseline
- external-agent
- rc-intake
- rc-target-fit
- rc-kpi
- rc-perf
- rc-ui-impl
- rc-ui-review
- rc-summary

## tag: baseline
  - capability committed-doc-links (prompts/manifest/code_content/capabilities/committed-doc-links.md)

## tag: rc-intake
  - capability rc-intake (prompts/manifest/code_content/capabilities/rc-intake.md)

## tag: rc-target-fit
  - capability rc-target-fit (prompts/manifest/code_content/capabilities/rc-target-fit.md)

## tag: rc-kpi
  - capability rc-kpi (prompts/manifest/code_content/capabilities/rc-kpi.md)

## tag: rc-perf
  - capability rc-perf (prompts/manifest/code_content/capabilities/rc-perf.md)

## tag: rc-ui-impl
  - capability rc-ui-impl (prompts/manifest/code_content/capabilities/rc-ui-impl.md)

## tag: rc-ui-review
  - capability rc-ui-review (prompts/manifest/code_content/capabilities/rc-ui-review.md)

## tag: rc-summary
  - capability rc-summary (prompts/manifest/code_content/capabilities/rc-summary.md)
EOF

seed_tree() {
  local dest="$1"
  mkdir -p "${dest}/.kotoshiro/kanban"
  mkdir -p "${dest}/prompts/manifest/code_content/capabilities"
  mkdir -p "${dest}/scripts/process/lib"
  cp "${REPO_ROOT}/.kotoshiro/kanban/lane_templates.yaml" "${dest}/.kotoshiro/kanban/lane_templates.yaml"
  cp "${REPO_ROOT}"/prompts/manifest/code_content/capabilities/rc-*.md \
    "${dest}/prompts/manifest/code_content/capabilities/"
  cp "${PY}" "${dest}/scripts/process/lib/requirement_change_lanes_check.py"
}

run_py() {
  local root="$1"
  local tags="${2:-${TAGS_FIXTURE}}"
  set +e
  out="$("${PYTHON_BIN}" "${root}/scripts/process/lib/requirement_change_lanes_check.py" \
    --repo-root "${root}" --tags-output "${tags}" 2>&1)"
  rc=$?
  set -e
}

expect_fail_rule() {
  local name="$1" rule="$2"
  shift 2
  local case_dir="${workdir}/${name}"
  rm -rf "${case_dir}"
  seed_tree "${case_dir}"
  (
    cd "${case_dir}"
    eval "$@"
  )
  run_py "${case_dir}"
  [[ "${rc}" -ne 0 ]] || fail "${name}: expected non-zero, got 0: ${out}"
  grep -q "rule=${rule}" <<<"${out}" || fail "${name}: expected rule=${rule} in: ${out}"
  pass "${name} (rule=${rule})"
}

expect_fail_rule drop-lane template-lanes \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"].pop()
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule next-skip template-lanes \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["nextLane"] = "KPIと測定の確定"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule next-none-literal template-lanes \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][-1]["nextLane"] = "none"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule stage-order-bad stage-order \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lanes = d["templates"]["requirement-change"]["lanes"]
# move UI実装 (index 4) before KPI (index 2)
ui = lanes.pop(4)
lanes.insert(2, ui)
d["templates"]["requirement-change"]["lanes"] = lanes
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule acs-baseline lane-stage \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["acsTags"] = ["rc-intake", "baseline"]
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule task-mismatch lane-stage \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["laneTaskCapability"] = "rc-kpi"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule completion-mismatch lane-proceed \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["completionCapability"] = "rc-kpi-proceed"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule proceed-tag lane-proceed \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi-proceed.md")
text = p.read_text(encoding="utf-8")
text = text.replace("  - rc-kpi\n", "  - rc-perf\n", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule missing-stage part-exists \
  'rm -f prompts/manifest/code_content/capabilities/rc-kpi.md'

expect_fail_rule cap-baseline part-tags \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
text = text.replace("tags:\n  - rc-intake\n", "tags:\n  - rc-intake\n  - baseline\n", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule drop-viewpoint viewpoint-coverage \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-target-fit-proceed.md")
text = p.read_text(encoding="utf-8")
text = text.replace("- `a3`\n", "", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule agreement-wrong proceed-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi-proceed.md")
text = p.read_text(encoding="utf-8")
text = text.replace("- `always`", "- `never`", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule requires-cycle stage-requires \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake-proceed.md")
text = p.read_text(encoding="utf-8")
text = text.replace("## 前提の段階\n\nなし\n", "## 前提の段階\n\n- `rc-summary`\n", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule drop-deliverable proceed-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-intake-proceed.md")
text = p.read_text(encoding="utf-8")
text = re.sub(r"## 成果物\n\n.*?\n\n## 判定の手順", "## 判定の手順", text, count=1, flags=re.S)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule reserved-completion reserved-name \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
text = text.replace("id: rc-kpi\n", "id: rc-kpi-completion\n", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule lane-word lane-independent \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
text = text + "\n次のレーンへ進める\n"
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule general-drop general-task-unchanged \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["general-task"]["lanes"].pop()
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

echo "ALL requirement-change lanes check self-tests passed"
