#!/usr/bin/env bash
# Self-test for check_requirement_change_lanes.sh (spec 000, 001, 002, 003, and 004).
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
  mkdir -p "${dest}/prompts/manifest/code_content/policies"
  cp "${REPO_ROOT}/prompts/manifest/code_content/policies/rc-navigator.md" \
    "${dest}/prompts/manifest/code_content/policies/rc-navigator.md"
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
d["templates"]["requirement-change"]["lanes"][0]["laneEvents"][0]["skills"] = ["rc-kpi"]
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule completion-mismatch lane-proceed \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["laneEvents"][1]["skills"] = ["rc-kpi-proceed"]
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
import re
p = Path("prompts/manifest/code_content/capabilities/rc-target-fit-proceed.md")
text = p.read_text(encoding="utf-8")
text2 = re.sub(r"(?m)^- `a3`.*\n", "", text, count=1)
assert text2 != text
p.write_text(text2, encoding="utf-8")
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

# --- spec 001 ---

expect_fail_rule nav-missing navigator-policy \
  'rm -f prompts/manifest/code_content/policies/rc-navigator.md'

expect_fail_rule nav-trigger navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = "mode: always"
assert old in text
text = text.replace(old, "mode: trigger", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule nav-baseline navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = "tags:" + NL + "  - rc-intake" + NL
assert old in text
text = text.replace(old, "tags:" + NL + "  - baseline" + NL + "  - rc-intake" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule nav-drop-heading navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "## 返信の形" + NL
assert old in text
text = text.replace(old, NL + "## 返信" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule term-drop term-table \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
lines = text.splitlines(keepends=True)
kept = [x for x in lines if not x.startswith("| `kpi_name` |")]
assert len(kept) == len(lines) - 1
text = "".join(kept)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule hito-in-stage no-hito \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
text = text + NL + "ヒトに確認する" + NL
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule hito-in-lane no-hito \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lane = d["templates"]["requirement-change"]["lanes"][0]
lane["description"] = "ヒトの合意を記録する。"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule old-description template-lanes \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lane = d["templates"]["requirement-change"]["lanes"][0]
lane["description"] = "ボタンを押すと、Cardbot が改修の目的やお困りのことを順にお伺いし、要件を一緒に整理します。書きかけの状態でも始められます。"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule drop-ask-subheading part-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "### 尋ねること" + NL
assert old in text
text = text.replace(old, NL + "### 質問" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule drop-result-wording proceed-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi-proceed.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "## 結果の書き方" + NL
assert old in text
text = text.replace(old, NL + "## 書き方" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule intake-agreement-never proceed-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake-proceed.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = "- `always`"
assert old in text
text = text.replace(old, "- `never`", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule nav-lane-word lane-independent \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
text = text + NL + "次のレーンへ進める" + NL
p.write_text(text, encoding="utf-8")
PY'

# Button wording (set by hand in Register Skills) must stay in sync.
expect_fail_rule button-title button-text \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
old = "成果の測り方を相談する"
assert old in text
text = text.replace(old, "KPIと測定の確定", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule button-description button-text \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
btn = "成果を測る指標について、現在の数値・目標・測り方・測る期間の案を Cardbot がお出しします。"
text = re.sub(
    r"(?ms)^description:\s*>-\s*\n(  .+\n)+(?=tags:)",
    "description: >-" + chr(10) + "  " + btn + chr(10),
    text,
    count=1,
)
p.write_text(text, encoding="utf-8")
PY'


# --- spec 002 ---

expect_fail_rule drop-completion lane-events \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lane = d["templates"]["requirement-change"]["lanes"][0]
lane["laneEvents"] = [e for e in lane["laneEvents"] if e.get("type") != "completion"]
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule visibility-wrong lane-events \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["laneEvents"][0]["visibility"] = "first_after_lane_enter"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule restore-shorthand lane-events \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lane = d["templates"]["requirement-change"]["lanes"][0]
lane.pop("laneEvents", None)
lane["laneTaskCapability"] = "rc-intake"
lane["completionCapability"] = "rc-intake-proceed"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule button-label-mismatch button-text \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["laneEvents"][0]["buttonLabel"] = "Run Task"
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule button-event-desc button-text \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
d["templates"]["requirement-change"]["lanes"][0]["laneEvents"][0]["description"] = ""
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule cap-desc-equals-button button-text \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
btn = "Cardbot が、改修の目的やお困りのことを順にお伺いし、要件を一緒に整理します。書きかけの状態でも始められます。"
text = re.sub(
    r"(?ms)^description:\s*>-\s*\n(  .+\n)+(?=tags:)",
    "description: >-" + chr(10) + "  " + btn + chr(10),
    text,
    count=1,
)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule cap-desc-wrong button-text \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
text = re.sub(
    r"(?ms)^description:\s*>-\s*\n(  .+\n)+(?=tags:)",
    "description: >-" + chr(10) + "  wrong agent description" + chr(10),
    text,
    count=1,
)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule lane-desc-equals-button template-lanes \
  'python3 - <<'"'"'PY'"'"'
import yaml
from pathlib import Path
p = Path(".kotoshiro/kanban/lane_templates.yaml")
d = yaml.safe_load(p.read_text(encoding="utf-8"))
lane = d["templates"]["requirement-change"]["lanes"][0]
lane["description"] = lane["laneEvents"][0]["description"]
p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY'

expect_fail_rule stage-table-row stage-table \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
old = "| 要件登録 | 要件の整理を相談する | 目的と改修対象の照合 |"
new = "| 要件登録 | 違う | 目的と改修対象の照合 |"
assert old in text
text = text.replace(old, new, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule stage-table-drop navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "## 工程とボタン" + NL
assert old in text
text = text.replace(old, NL + "## 工程" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule nav-drop-card-motion navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "## カードの動き方" + NL
assert old in text
text = text.replace(old, NL + "## 動き方" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule next-button-missing part-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
old = "変える画面が目的に合うか確かめる"
assert old in text
text = text.replace(old, "次の工程の作業", 1)
p.write_text(text, encoding="utf-8")
PY'

# --- spec 003 ---

expect_fail_rule drop-advance-gate advance-gate \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-common.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = NL + "## 工程を進める案内" + NL
assert old in text
text = text.replace(old, NL + "## 案内" + NL, 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule drop-commit-verify commit-verify \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-common.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
old = "**`git push` が成功したこと（終了コード 0）を確かめる。** 成功するまで、「検討の記録を更新しました」に相当する文を返信に書かない。" + NL
assert old in text
text = text.replace(old, "", 1)
old2 = "このとき、「工程を進める案内」の完了・次工程の案内は出さない。" + NL
assert old2 in text
text = text.replace(old2, "", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule nav-drop-gate navigator-policy \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/policies/rc-navigator.md")
text = p.read_text(encoding="utf-8")
old = "共通の決まり「工程を進める案内」の条件を満たしたときだけ出す。満たさないのに、完了や次の工程への操作を案内しない。"
assert old in text
text = text.replace(old, "次の操作を待つ。", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule proceed-drop-undet proceed-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake-proceed.md")
text = p.read_text(encoding="utf-8")
NL = chr(10)
for s in [
    "2a. 観点について「結果がある」とは、決定ログにその観点のエントリがあり、`result` が `ok`・`concern`・`undeterminable` のいずれかであること。`undeterminable`（判定不能）と `concern`（懸念あり）は欠けに数えず、注記にする。" + NL,
    "5a. 成果物について「ある」とは、決定ログの `artifacts` にパスがあり、そのパスのファイルが作業ツリーに存在すること。パスだけの記載は足りない。" + NL,
]:
    assert s in text
    text = text.replace(s, "", 1)
text = text.replace("「判定不能」（`undeterminable`）や「懸念あり」（`concern`）", "「判定不能」や「懸念あり」", 1)
# Also remove remaining undeterminable in 判定の手順 if any left that would still pass
text = text.replace("`undeterminable`", "`unknown`", 1)
p.write_text(text, encoding="utf-8")
PY'

expect_fail_rule ask-drop-gate part-sections \
  'python3 - <<'"'"'PY'"'"'
from pathlib import Path
p = Path("prompts/manifest/code_content/capabilities/rc-intake.md")
text = p.read_text(encoding="utf-8")
text = text.replace("共通の決まり「工程を進める案内」の条件を満たさないとき", "聞き取りの途中", 1)
text = text.replace("了承をいただき、かつ「工程を進める案内」の条件を満たしたとき", "了承をいただいた後", 1)
assert "工程を進める案内" not in text.split("### 次にお願いすること", 1)[1].split("## 決定ログ", 1)[0]
p.write_text(text, encoding="utf-8")
PY'

# --- spec 004 ---
# Helper used by the spec 004 cases below: replace text in a manifest file, failing loudly
# when the old text is absent so a drifting manifest cannot make a case pass vacuously.
REPLACE_PY='
import sys
from pathlib import Path
rel, mode = sys.argv[1], sys.argv[4]
# "@BT@" stands for a backtick, which cannot be written inside the eval-ed case strings.
old = sys.argv[2].replace("@BT@", chr(96))
new = sys.argv[3].replace("@BT@", chr(96))
p = Path(rel)
text = p.read_text(encoding="utf-8")
assert old in text, "old text not found: " + old
text = text.replace(old, new) if mode == "all" else text.replace(old, new, 1)
p.write_text(text, encoding="utf-8")
'
CAPS="prompts/manifest/code_content/capabilities"
NAVP="prompts/manifest/code_content/policies/rc-navigator.md"
replace_in() {
  # replace_in <file> <old> <new> [all]
  "${PYTHON_BIN}" -c "${REPLACE_PY}" "$1" "$2" "$3" "${4:-one}"
}

expect_fail_rule soft-hard-stop soft-order \
  'replace_in "${CAPS}/rc-common.md" "作業を止めない" "作業しない"'

expect_fail_rule soft-stage-prereq soft-order \
  'replace_in "${CAPS}/rc-kpi.md" "が @BT@done@BT@ だと望ましい。" "が @BT@done@BT@ であること。"'

expect_fail_rule soft-nav-order soft-order \
  'replace_in "${NAVP}" "強制ではない" "強制である"'

expect_fail_rule change-drop-section change-prior \
  'replace_in "${CAPS}/rc-common.md" "## 前の工程の内容を変える依頼" "## 前の工程"'

expect_fail_rule change-table-wrong change-prior \
  'replace_in "${CAPS}/rc-common.md" "| 要件登録 | 要件の整理を相談する |" "| 要件登録 | 違う |"'

expect_fail_rule change-ui-review-ref change-prior \
  'replace_in "${CAPS}/rc-ui-review.md" "前の工程の内容を変える依頼" "別の依頼" all'

expect_fail_rule handoff-drop-format handoff-note \
  'replace_in "${CAPS}/rc-common.md" "handoffs" "notes" all'

expect_fail_rule handoff-drop-stage handoff-note \
  'replace_in "${CAPS}/rc-perf.md" "申し送り" "メモ" all'

expect_fail_rule override-drop user-override \
  'replace_in "${CAPS}/rc-common.md" "断らない" "断る" all'

expect_fail_rule bare-macro bare-reference \
  'printf "\n{{capability:rc-common}}\n" >> "${CAPS}/rc-intake.md"'

expect_fail_rule read-first-drop-heading read-first \
  'replace_in "${CAPS}/rc-kpi.md" "## 先に読むもの" "## 読むもの"'

expect_fail_rule read-first-drop-viewpoints read-first \
  'replace_in "${CAPS}/rc-perf.md" "{{capability:rc-perf-viewpoints}}" "rc-perf-viewpoints" all'

expect_fail_rule viewpoint-undefined viewpoint-defined \
  '"${PYTHON_BIN}" - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-ui-review.md")
text = p.read_text(encoding="utf-8")
text2 = re.sub(r"(?m)^- `i1`.*$", "- `i1`", text, count=1)
assert text2 != text
p.write_text(text2, encoding="utf-8")
PY'

expect_fail_rule proceed-viewpoint-undefined viewpoint-defined \
  '"${PYTHON_BIN}" - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-target-fit-proceed.md")
text = p.read_text(encoding="utf-8")
text2 = re.sub(r"(?m)^- `a1`.*$", "- `a1`", text, count=1)
assert text2 != text
p.write_text(text2, encoding="utf-8")
PY'

expect_fail_rule viewpoint-sync-drift viewpoint-sync \
  'replace_in "${CAPS}/rc-perf-viewpoints.md" "画像・データ量" "画像量"'

expect_fail_rule gloss-drop status-gloss \
  '"${PYTHON_BIN}" - <<'"'"'PY'"'"'
from pathlib import Path
import re
p = Path("prompts/manifest/code_content/capabilities/rc-kpi.md")
text = p.read_text(encoding="utf-8")
text2 = re.sub(r"(?m)^`status` の値は.*\n", "", text, count=1)
assert text2 != text
p.write_text(text2, encoding="utf-8")
PY'

expect_fail_rule gloss-altered status-gloss \
  'replace_in "${CAPS}/rc-kpi.md" "見直しを勧める" "見直す"'

expect_fail_rule proceed-guide-drop proceed-log-guide \
  'replace_in "${CAPS}/rc-kpi-proceed.md" "## 決定ログの見方" "## 決定ログ"'

expect_fail_rule proceed-guide-path-drop proceed-log-guide \
  'replace_in "${CAPS}/rc-kpi-proceed.md" "prompts/requirement-change/decision-log.yaml" "決定ログ"'

# Deployed skill must tell the reader to read the shared files, with the target path inside
# the sentence (a bare path line gives no reason to open it).
deploy_dir="${workdir}/deploy-read-instruction"
rm -rf "${deploy_dir}"
mkdir -p "${deploy_dir}"
cp -r "${REPO_ROOT}/prompts" "${deploy_dir}/prompts"
command -v tt >/dev/null 2>&1 || fail "deploy-read-instruction: tt command not found"
tt prompt deploy --target claude-code --tags rc-ui-review --workspace "${deploy_dir}" >/dev/null 2>&1 \
  || fail "deploy-read-instruction: tt prompt deploy failed"
deployed="${deploy_dir}/.claude/skills/rc-ui-review/SKILL.md"
[[ -f "${deployed}" ]] || fail "deploy-read-instruction: deployed skill missing: ${deployed}"
grep -Eq '共通の決まり（[^）]*\.claude/skills/rc-common/SKILL\.md[^）]*）' "${deployed}" \
  || fail "deploy-read-instruction: rc-common path not inside the read-first sentence"
grep -Eq '返信の決まり（[^）]*\.claude/rules/rc-navigator\.md[^）]*）' "${deployed}" \
  || fail "deploy-read-instruction: rc-navigator path not inside the read-first sentence"
grep -Eq '観点の定義（[^）]*\.claude/skills/rc-perf-viewpoints/SKILL\.md[^）]*）' "${deployed}" \
  || fail "deploy-read-instruction: rc-perf-viewpoints path not inside the read-first sentence"
pass "deploy-read-instruction"

# The baseline section of `tt prompt tags` must not list rc-* entities.
case_dir="${workdir}/baseline-in-tags-output"
seed_tree "${case_dir}"
BAD_TAGS="${workdir}/tags-baseline-rc.txt"
awk '{ print } /^## tag: baseline$/ { print "  - policy rc-navigator (prompts/manifest/code_content/policies/rc-navigator.md)" }' \
  "${TAGS_FIXTURE}" >"${BAD_TAGS}"
grep -q 'policy rc-navigator' "${BAD_TAGS}" || fail "baseline-in-tags-output: fixture not prepared"
run_py "${case_dir}" "${BAD_TAGS}"
[[ "${rc}" -ne 0 ]] || fail "baseline-in-tags-output: expected non-zero, got 0: ${out}"
grep -q "rule=part-tags" <<<"${out}" || fail "baseline-in-tags-output: expected rule=part-tags in: ${out}"
pass "baseline-in-tags-output (rule=part-tags)"

echo "ALL requirement-change lanes check self-tests passed"
