#!/usr/bin/env python3
"""Validate requirement-change Kanban lanes and rc-* ACS entities (spec 000, 001, 002, 003, 004)."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print(
        "rc_lanes_check_failed rule=python "
        "file=scripts/process/lib/requirement_change_lanes_check.py "
        "detail=pyyaml-missing"
    )
    sys.exit(1)

STAGE_ORDER = [
    "rc-intake",
    "rc-target-fit",
    "rc-kpi",
    "rc-perf",
    "rc-ui-impl",
    "rc-ui-review",
    "rc-summary",
]
LANE_TITLES = [
    "要件登録",
    "目的と改修対象の照合",
    "KPIと測定の確定",
    "性能リスクの見積もり",
    "UI実装",
    "UIプロトタイプ確認",
    "検討内容まとめ",
]
LANE_DESC_COMMON = (
    "始めるときは、カードのボタンを押してください。"
    "お返事は、コメントの先頭に @cardbot を付けて書いてください。"
)
LANE_DESC_PREFIXES = [
    "この工程では、改修の目的、いまお困りのこと、変えたい画面と内容を決めます。まとめた内容をご了承いただくと、次へ進めます。",
    "この工程では、どの画面を改修するかを決めます。改修する画面が決まると、次へ進めます。",
    "この工程では、改修の成果を何で、いつ、どう測るかを決めます。現在の数値、目標、測り方、測る期間が決まると、次へ進めます。",
    "この工程では、改修で画面の表示が遅くならないかを確かめます。心配な点が無いか、対応が決まると、次へ進めます。",
    "この工程では、ここまでに決めた内容で、変更の案と試作画面を作ります。試作画面ができると、次へ進めます。",
    "この工程では、試作画面をご覧いただき、直したい点を反映します。試作画面をご了承いただくと、次へ進めます。",
    "この工程では、決めたことと、開発へ引き継ぐ内容をまとめます。まとめをご確認いただくと、完了です。",
]
LANE_DESCRIPTIONS = [f"{p} {LANE_DESC_COMMON}" for p in LANE_DESC_PREFIXES]
# Action button label and description per lane (spec 001 R8 / 002 R1). Seeded via laneEvents.
BUTTON_LABELS = [
    "要件の整理を相談する",
    "変える画面が目的に合うか確かめる",
    "成果の測り方を相談する",
    "表示の速さへの影響を確かめる",
    "試作画面を作る",
    "試作画面の確認を進める",
    "検討結果をまとめる",
]
BUTTON_DESCRIPTIONS = [
    "Cardbot が、改修の目的やお困りのことを順にお伺いし、要件を一緒に整理します。書きかけの状態でも始められます。",
    "変えたい画面が目的に合っているかを Cardbot が調べ、より効果のありそうな画面があればご提案します。",
    "成果を測る指標について、現在の数値・目標・測り方・測る期間の案を Cardbot がお出しします。",
    "この改修で画面の表示が遅くならないかを Cardbot が見積もり、心配な点があればお知らせします。",
    "ここまでに決めた内容で、Cardbot が変更の案と試作画面を作ります。数分かかります。",
    "試作画面へのご要望を Cardbot が反映します。ご要望は、先にコメントでお知らせください。",
    "ここまでに決めたことと、開発へ引き継ぐ内容を Cardbot がまとめます。",
]
# Agent-facing skill description (spec 002 R2). Must differ from BUTTON_DESCRIPTIONS.
CAPABILITY_DESCRIPTIONS = [
    "要件変更のカードで、担当者から改修の目的・困りごと・変えたい画面と内容を聞き取り、要件にまとめる。検討の記録がまだ無いとき、または聞き取りが終わっていないときに使う。",
    "要件変更のカードで、変えたい画面が改修の目的に合うかを調べ、改修する画面を決める。聞き取りが終わり、改修する画面がまだ決まっていないときに使う。",
    "要件変更のカードで、成果を測る指標の現在値・目標・測り方・測る期間を決める。改修する画面が決まり、成果の測り方がまだ決まっていないときに使う。",
    "要件変更のカードで、改修が画面の表示の速さに与える影響を見積もる。成果の測り方が決まり、影響の見積もりがまだ無いときに使う。",
    "要件変更のカードで、決まった内容から変更の案と試作画面を作る。影響の見積もりが終わり、試作画面がまだ無いとき、または作り直すときに使う。",
    "要件変更のカードで、試作画面への担当者の要望を変更の案へ反映し、確認をもらう。試作画面があり、担当者の確認がまだ終わっていないときに使う。",
    "要件変更のカードで、決まったことと開発へ引き継ぐ内容をまとめる。試作画面の確認が終わったときに使う。",
]
EXPECTED_MODEL = "claude-opus-5"
GENERAL_TASK_TITLES = ["ドラフト", "調査", "実装中", "確認", "リリース", "完了"]
STAGE_REQUIRES: dict[str, list[str]] = {
    "rc-intake": [],
    "rc-target-fit": ["rc-intake"],
    "rc-kpi": ["rc-target-fit"],
    "rc-perf": ["rc-target-fit"],
    "rc-ui-impl": ["rc-kpi", "rc-perf"],
    "rc-ui-review": ["rc-ui-impl"],
    "rc-summary": ["rc-ui-review"],
}
STAGE_VIEWPOINTS: dict[str, list[str]] = {
    "rc-intake": ["requirement-what", "requirement-why", "u1"],
    "rc-target-fit": ["a1", "a2", "a3"],
    "rc-kpi": ["u2", "u3", "u4", "a4"],
    "rc-perf": ["i1", "i2", "i3", "i4"],
    "rc-ui-impl": ["i1", "i2"],
    "rc-ui-review": ["i1", "i2"],
    "rc-summary": [],
}
AGREEMENT = {
    "rc-intake": "always",
    "rc-target-fit": "always",
    "rc-kpi": "always",
    "rc-perf": "on-concern",
    "rc-ui-impl": "never",
    "rc-ui-review": "always",
    "rc-summary": "never",
}
DIALOGUE_HEADING = "担当者とのやり取り"
DIALOGUE_SUBHEADINGS = ["伝えること", "尋ねること", "次にお願いすること"]
AGREEMENT_HEADING = "担当者の合意"
READ_FIRST_HEADING = "先に読むもの"
PROCEED_GUIDE_HEADING = "決定ログの見方"
STAGE_HEADINGS = [
    READ_FIRST_HEADING,
    "前提",
    "すること",
    "観点",
    DIALOGUE_HEADING,
    "決定ログに書くこと",
]
PROCEED_HEADINGS = [
    PROCEED_GUIDE_HEADING,
    "前提の段階",
    "観点",
    "必須の項目",
    AGREEMENT_HEADING,
    "成果物",
    "判定の手順",
    "結果の書き方",
]
NAVIGATOR_ID = "rc-navigator"
NAVIGATOR_REL = "prompts/manifest/code_content/policies/rc-navigator.md"
NAVIGATOR_HEADINGS = [
    "役割",
    "相手",
    "目的",
    "ふるまい",
    "カードの動き方",
    "言葉づかい",
    "項目の呼び方",
    "工程とボタン",
    "返信の形",
    "コメントから始まったとき",
]
STAGE_TABLE_HEADING = "工程とボタン"
ADVANCE_GATE_HEADING = "工程を進める案内"
COMMIT_HEADING = "コミット"
COMMON_REL = "prompts/manifest/code_content/capabilities/rc-common.md"
TERM_HEADING = "項目の呼び方"
# Item id -> wording shown to the requirements owner (spec 001 R3-5).
TERM_TABLE = [
    ("purpose", "改修の目的（どうなったらうれしいか）"),
    ("problem", "いまお困りのこと"),
    ("business_requirements", "守りたい条件・ご要望"),
    ("target_screens", "変えたい画面"),
    ("change_summary", "変えたい内容"),
    ("kpi_name", "成果を測る指標"),
    ("confirmed_target_screens", "改修する画面（決定）"),
    ("kpi_baseline", "現在の数値"),
    ("kpi_target", "目標の数値"),
    ("measurement_method", "測り方"),
    ("measurement_period", "測る期間"),
]
# Word that must not appear in anything Cardbot reads or the board shows (spec 001 R10).
FORBIDDEN_WORD = "ヒト"
PERF_VP_TAGS = ["rc-perf", "rc-ui-impl", "rc-ui-review"]
TWELVE_VIEWPOINTS = [
    "a1",
    "a2",
    "a3",
    "a4",
    "i1",
    "i2",
    "i3",
    "i4",
    "u1",
    "u2",
    "u3",
    "u4",
]

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.DOTALL)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
SUBHEADING_RE = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)
TERM_ROW_RE = re.compile(r"^\|\s*`([a-z_]+)`\s*\|\s*(.+?)\s*\|\s*$", re.MULTILINE)
BULLET_ID_RE = re.compile(r"^-\s+`([^`]+)`\s*$", re.MULTILINE)
BULLET_PLAIN_RE = re.compile(r"^-\s+([A-Za-z0-9_-]+)\s*$", re.MULTILINE)
LANE_WORD_RE = re.compile(r"(?<![A-Za-z])lane(?![A-Za-z])", re.IGNORECASE)

# --- spec 004: flexible stage order and standalone manifests ---
DECISION_LOG_PATH = "prompts/requirement-change/decision-log.yaml"
CHANGE_PRIOR_HEADING = "前の工程の内容を変える依頼"
HANDOFF_HEADING = "申し送り"
PREREQ_HEADING = "前提とやり直し"
STATUS_GLOSS = (
    "`status` の値は、`needs-human`（担当者のお返事待ち）、`done`（この段階が終わった）、"
    "`stale`（前の工程が変わったので見直しを勧める）である。"
    "観点の `result` の値は、`ok`（問題なし）、`concern`（気になる点あり）、"
    "`undeterminable`（確かめる材料が無く、判定できない）である。"
)
PROCEED_READ_KEYS = [
    "stages.<段階の id>.status",
    "stages.<段階の id>.viewpoints.<観点の id>.result",
    "stages.<段階の id>.agreement",
    "stages.<段階の id>.artifacts",
    "requirement",
]
PERF_VIEWPOINT_IDS = ["i1", "i2", "i3", "i4"]
STAGES_WITH_PERF_VP = ["rc-perf", "rc-ui-impl", "rc-ui-review"]
STAGES_WITH_HANDOFF = STAGE_ORDER[:-1]
STAGES_WITH_CHANGE_PRIOR = STAGE_ORDER[1:]
STAGES_SOFT_PREREQ = [s for s in STAGE_ORDER if STAGE_REQUIRES[s]]
BARE_MACRO_RE = re.compile(
    r"^(?:[-*]\s+)?\{\{(?:capability|policy|procedure):[^}]+\}\}\s*$", re.MULTILINE
)
MACRO_CAP_RE = re.compile(r"\{\{capability:([a-z0-9-]+)\}\}")
MACRO_POLICY_RE = re.compile(r"\{\{policy:([a-z0-9-]+)\}\}")
VP_BULLET_RE = re.compile(r"^-[ \t]+`([^`]+)`[:：]?[ \t]*(.*?)[ \t]*$", re.MULTILINE)
MIN_VIEWPOINT_DEF_LEN = 8


def lane_action_button(lane: dict) -> dict | None:
    for ev in lane.get("laneEvents") or []:
        if isinstance(ev, dict) and ev.get("type") == "action_button":
            return ev
    return None


def lane_completion(lane: dict) -> dict | None:
    for ev in lane.get("laneEvents") or []:
        if isinstance(ev, dict) and ev.get("type") == "completion":
            return ev
    return None


def parse_stage_table(section: str) -> list[tuple[str, str, str]]:
    """Parse markdown rows | stage | button | next | from a section body."""
    rows: list[tuple[str, str, str]] = []
    for line in section.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        parts = [p.strip() for p in s.strip("|").split("|")]
        if len(parts) != 3:
            continue
        if parts[0] in ("工程", ":---", "---") or parts[0].startswith(":"):
            continue
        rows.append((parts[0], parts[1], parts[2]))
    return rows



def fail(failures: list[str], rule: str, file: str, detail: str) -> None:
    line = f"rc_lanes_check_failed rule={rule} file={file} detail={detail}"
    failures.append(line)
    print(line)


def normalize_tags(raw) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(x) for x in raw]
    return []


def parse_capability(path: Path) -> tuple[dict, str] | None:
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    return meta, body


def section_body(body: str, heading: str) -> str | None:
    matches = list(HEADING_RE.finditer(body))
    for i, m in enumerate(matches):
        if m.group(1).strip() == heading:
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
            return body[start:end]
    return None


def bullet_ids(section: str) -> list[str]:
    ids = BULLET_ID_RE.findall(section)
    if ids:
        return ids
    return BULLET_PLAIN_RE.findall(section)


def headings_present(body: str) -> set[str]:
    return {m.group(1).strip() for m in HEADING_RE.finditer(body)}


def load_rc_capabilities(cap_dir: Path) -> dict[str, tuple[Path, dict, str]]:
    out: dict[str, tuple[Path, dict, str]] = {}
    if not cap_dir.is_dir():
        return out
    for path in sorted(cap_dir.glob("rc-*.md")):
        parsed = parse_capability(path)
        if parsed is None:
            continue
        meta, body = parsed
        cid = str(meta.get("id") or path.stem)
        out[cid] = (path, meta, body)
    return out


def parse_tags_output(text: str) -> dict[str, list[str]]:
    """Map tag name -> list of entity ids mentioned under that tag section."""
    tags: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        hm = re.match(r"^##\s+tag:\s+(\S+)\s*$", line)
        if hm:
            current = hm.group(1)
            tags.setdefault(current, [])
            continue
        if current is None:
            # also accept bare tag lines like "- rc-intake"
            bare = re.match(r"^-\s+(rc-[a-z0-9-]+)\s*$", line)
            if bare:
                tags.setdefault(bare.group(1), [])
            continue
        em = re.match(r"^\s*-\s+\w+\s+(\S+)", line)
        if em:
            tags[current].append(em.group(1))
    return tags


def has_cycle(requires: dict[str, list[str]]) -> bool:
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in requires.get(node, []):
            if dfs(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(dfs(n) for n in requires)


def check_navigator(root: Path, failures: list[str]) -> None:
    """Rules navigator-policy, term-table and lane-independent for the shared policy."""
    path = root / NAVIGATOR_REL
    parsed = parse_capability(path) if path.is_file() else None
    if parsed is None:
        fail(failures, "navigator-policy", NAVIGATOR_REL, "missing")
        return
    meta, body = parsed
    kind = meta.get("kind")
    if kind != "policy":
        fail(failures, "navigator-policy", NAVIGATOR_REL, f"kind want=policy got={kind}")
    if str(meta.get("id")) != NAVIGATOR_ID:
        fail(
            failures,
            "navigator-policy",
            NAVIGATOR_REL,
            f"id want={NAVIGATOR_ID} got={meta.get('id')}",
        )
    activation = meta.get("activation") or {}
    mode = activation.get("mode") if isinstance(activation, dict) else None
    if mode != "always":
        fail(failures, "navigator-policy", NAVIGATOR_REL, f"activation want=always got={mode}")
    tags = normalize_tags(meta.get("tags"))
    if "baseline" in tags:
        fail(failures, "navigator-policy", NAVIGATOR_REL, "baseline-tag-present")
    if sorted(tags) != sorted(STAGE_ORDER):
        fail(failures, "navigator-policy", NAVIGATOR_REL, f"tags want={STAGE_ORDER} got={tags}")
    present = headings_present(body)
    for h in NAVIGATOR_HEADINGS:
        if h not in present:
            fail(failures, "navigator-policy", NAVIGATOR_REL, f"missing-heading={h}")

    motion = section_body(body, "カードの動き方")
    if motion is not None:
        if "工程を進める案内" not in motion and not (
            "満た" in motion and "次の工程" in motion
        ):
            fail(
                failures,
                "navigator-policy",
                NAVIGATOR_REL,
                "missing-advance-gate-in-card-motion",
            )

    term_sec = section_body(body, TERM_HEADING)
    if term_sec is None:
        fail(failures, "term-table", NAVIGATOR_REL, "missing-section")
    else:
        rows = {m.group(1): m.group(2).strip() for m in TERM_ROW_RE.finditer(term_sec)}
        for item_id, wording in TERM_TABLE:
            if item_id not in rows:
                fail(failures, "term-table", NAVIGATOR_REL, f"missing-term={item_id}")
            elif rows[item_id] != wording:
                fail(
                    failures,
                    "term-table",
                    NAVIGATOR_REL,
                    f"term={item_id} want={wording!r} got={rows[item_id]!r}",
                )

    # The shared policy must not know specific lanes either (spec 000 R10).
    if "レーン" in body or LANE_WORD_RE.search(body):
        fail(failures, "lane-independent", NAVIGATOR_REL, "lane-word-in-body")


def check_button_text(
    root: Path,
    failures: list[str],
    tpl_rel: str,
    cap_rel: str,
    caps: dict[str, tuple[Path, dict, str]],
    lanes: list,
) -> None:
    """Rule button-text: laneEvents button wording and agent-facing capability descriptions."""
    for i, stage in enumerate(STAGE_ORDER):
        label = BUTTON_LABELS[i]
        btn_desc = BUTTON_DESCRIPTIONS[i]
        agent_desc = CAPABILITY_DESCRIPTIONS[i]
        if i < len(lanes) and isinstance(lanes[i], dict):
            action = lane_action_button(lanes[i])
            if action is None:
                fail(failures, "button-text", tpl_rel, f"missing-action-button[{i}]")
            else:
                if str(action.get("buttonLabel") or "") != label:
                    fail(
                        failures,
                        "button-text",
                        tpl_rel,
                        f"buttonLabel[{i}] want={label!r} got={action.get('buttonLabel')!r}",
                    )
                if str(action.get("description") or "").strip() != btn_desc:
                    fail(
                        failures,
                        "button-text",
                        tpl_rel,
                        f"event-description[{i}] mismatch",
                    )
        if stage not in caps:
            continue
        rel = f"{cap_rel}/{stage}.md"
        meta = caps[stage][1]
        if str(meta.get("title") or "") != label:
            fail(failures, "button-text", rel, f"title want={label!r} got={meta.get('title')!r}")
        got_desc = str(meta.get("description") or "").strip()
        if got_desc == btn_desc:
            fail(failures, "button-text", rel, "description-equals-button")
        if got_desc != agent_desc:
            fail(failures, "button-text", rel, "description-mismatch")


def check_lane_events(failures: list[str], tpl_rel: str, lanes: list) -> None:
    """Rule lane-events: each requirement-change lane has R1-shaped laneEvents."""
    if len(lanes) != 7:
        return
    for i, lane in enumerate(lanes):
        if not isinstance(lane, dict):
            fail(failures, "lane-events", tpl_rel, f"lane[{i}] not-a-map")
            continue
        for key in ("laneTaskCapability", "completionCapability", "kickoffCapability"):
            if key in lane:
                fail(failures, "lane-events", tpl_rel, f"shorthand-present[{i}] key={key}")
        events = lane.get("laneEvents")
        if not isinstance(events, list) or len(events) != 2:
            fail(
                failures,
                "lane-events",
                tpl_rel,
                f"laneEvents[{i}] want-len=2 got={0 if not isinstance(events, list) else len(events)}",
            )
            continue
        stage = STAGE_ORDER[i]
        action, completion = events[0], events[1]
        if not isinstance(action, dict) or action.get("type") != "action_button":
            fail(failures, "lane-events", tpl_rel, f"laneEvents[{i}][0] want=action_button")
        else:
            if "id" in action:
                fail(failures, "lane-events", tpl_rel, f"laneEvents[{i}][0] has-id")
            if action.get("visibility") != "always":
                fail(
                    failures,
                    "lane-events",
                    tpl_rel,
                    f"visibility[{i}] want=always got={action.get('visibility')!r}",
                )
            skills = action.get("skills")
            if skills != [stage]:
                fail(
                    failures,
                    "lane-events",
                    tpl_rel,
                    f"action-skills[{i}] want=[{stage}] got={skills}",
                )
        if not isinstance(completion, dict) or completion.get("type") != "completion":
            fail(failures, "lane-events", tpl_rel, f"laneEvents[{i}][1] want=completion")
        else:
            if "id" in completion:
                fail(failures, "lane-events", tpl_rel, f"laneEvents[{i}][1] has-id")
            proceed_id = f"{stage}-proceed"
            skills = completion.get("skills")
            if skills != [proceed_id]:
                fail(
                    failures,
                    "lane-events",
                    tpl_rel,
                    f"completion-skills[{i}] want=[{proceed_id}] got={skills}",
                )
            desc = completion.get("description")
            if desc not in (None, ""):
                fail(failures, "lane-events", tpl_rel, f"completion-description[{i}] present")


def check_stage_table(root: Path, failures: list[str]) -> None:
    """Rule stage-table: navigator table matches lane titles, button labels, nextLane."""
    path = root / NAVIGATOR_REL
    parsed = parse_capability(path) if path.is_file() else None
    if parsed is None:
        fail(failures, "stage-table", NAVIGATOR_REL, "missing")
        return
    _meta, body = parsed
    section = section_body(body, STAGE_TABLE_HEADING)
    if section is None:
        fail(failures, "stage-table", NAVIGATOR_REL, "missing-section")
        return
    rows = parse_stage_table(section)
    if len(rows) != 7:
        fail(failures, "stage-table", NAVIGATOR_REL, f"row-count want=7 got={len(rows)}")
        return
    for i, (stage_name, button, next_name) in enumerate(rows):
        if stage_name != LANE_TITLES[i]:
            fail(
                failures,
                "stage-table",
                NAVIGATOR_REL,
                f"stage[{i}] want={LANE_TITLES[i]!r} got={stage_name!r}",
            )
        if button != BUTTON_LABELS[i]:
            fail(
                failures,
                "stage-table",
                NAVIGATOR_REL,
                f"button[{i}] want={BUTTON_LABELS[i]!r} got={button!r}",
            )
        want_next = "（なし）" if i == 6 else LANE_TITLES[i + 1]
        if next_name != want_next:
            fail(
                failures,
                "stage-table",
                NAVIGATOR_REL,
                f"next[{i}] want={want_next!r} got={next_name!r}",
            )


def check_advance_and_commit(root: Path, failures: list[str]) -> None:
    """Rules advance-gate and commit-verify on rc-common (spec 003)."""
    rel = COMMON_REL
    path = root / rel
    parsed = parse_capability(path) if path.is_file() else None
    if parsed is None:
        fail(failures, "advance-gate", rel, "missing")
        fail(failures, "commit-verify", rel, "missing")
        return
    _meta, body = parsed
    present = headings_present(body)
    if ADVANCE_GATE_HEADING not in present:
        fail(failures, "advance-gate", rel, f"missing-heading={ADVANCE_GATE_HEADING}")
    else:
        sec = section_body(body, ADVANCE_GATE_HEADING) or ""
        if "満たしたときだけ" not in sec and "同じチェック" not in sec:
            fail(failures, "advance-gate", rel, "missing-gate-condition")
        if "出さない" not in sec and "案内しない" not in sec:
            fail(failures, "advance-gate", rel, "missing-no-advance-when-incomplete")
    if COMMIT_HEADING not in present:
        fail(failures, "commit-verify", rel, f"missing-heading={COMMIT_HEADING}")
    else:
        sec = section_body(body, COMMIT_HEADING) or ""
        if "push" not in sec.lower() and "終了コード" not in sec:
            fail(failures, "commit-verify", rel, "missing-push-verify")
        if "出さない" not in sec:
            fail(failures, "commit-verify", rel, "missing-no-advance-on-push-fail")


def check_forbidden_word(root: Path, failures: list[str], tpl_rel: str, cap_rel: str) -> None:
    """Rule no-hito: scan raw text (frontmatter included) of everything Cardbot reads."""
    targets = [root / tpl_rel, root / NAVIGATOR_REL]
    cap_dir = root / cap_rel
    if cap_dir.is_dir():
        targets.extend(sorted(cap_dir.glob("rc-*.md")))
    for path in targets:
        if not path.is_file():
            continue
        if FORBIDDEN_WORD in path.read_text(encoding="utf-8"):
            rel = str(path.relative_to(root)).replace("\\", "/")
            fail(failures, "no-hito", rel, "forbidden-word")


def viewpoint_defs(section: str) -> list[tuple[str, str]]:
    """Return [(viewpoint id, definition text)] from a 観点 section.

    A bullet may be id-only (definition is empty) or carry a definition after
    an optional colon.
    """
    return [(m.group(1), m.group(2)) for m in VP_BULLET_RE.finditer(section)]


def cap_rel_path(cap_rel: str, cid: str) -> str:
    return f"{cap_rel}/{cid}.md"


def check_soft_order(
    root: Path, failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule soft-order: stage order is a recommendation, never a reason to stop work."""
    if "rc-common" in caps:
        rel = cap_rel_path(cap_rel, "rc-common")
        sec = section_body(caps["rc-common"][2], PREREQ_HEADING)
        if sec is None:
            fail(failures, "soft-order", rel, f"missing-heading={PREREQ_HEADING}")
        else:
            if "作業しない" in sec or "伝えて終わる" in sec:
                fail(failures, "soft-order", rel, "hard-stop-wording")
            if "作業を止めない" not in sec:
                fail(failures, "soft-order", rel, "missing-no-stop")
    for stage in STAGES_SOFT_PREREQ:
        if stage not in caps:
            continue
        rel = cap_rel_path(cap_rel, stage)
        sec = section_body(caps[stage][2], "前提")
        if sec is not None and "望ましい" not in sec:
            fail(failures, "soft-order", rel, "prereq-not-soft")
    nav = root / NAVIGATOR_REL
    parsed = parse_capability(nav) if nav.is_file() else None
    if parsed is not None:
        body = parsed[1]
        if "強制ではない" not in body:
            fail(failures, "soft-order", NAVIGATOR_REL, "missing-not-enforced")
        motion = section_body(body, "カードの動き方") or ""
        if "依頼された作業" not in motion:
            fail(failures, "soft-order", NAVIGATOR_REL, "nav-order-not-soft")


def parse_return_table(section: str) -> list[tuple[str, str, str]]:
    """Parse rows | 変えたい内容 | 戻し先の工程 | ボタン | from a section body."""
    rows: list[tuple[str, str, str]] = []
    for line in section.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        parts = [p.strip() for p in s.strip("|").split("|")]
        if len(parts) != 3:
            continue
        if parts[0] == "変えたい内容" or parts[0].startswith(":") or parts[0] == "---":
            continue
        rows.append((parts[0], parts[1], parts[2]))
    return rows


def check_change_prior(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule change-prior: upstream changes are sent back, not rewritten downstream."""
    if "rc-common" in caps:
        rel = cap_rel_path(cap_rel, "rc-common")
        sec = section_body(caps["rc-common"][2], CHANGE_PRIOR_HEADING)
        if sec is None:
            fail(failures, "change-prior", rel, f"missing-heading={CHANGE_PRIOR_HEADING}")
        else:
            for word in ("書き換えない", "戻し先", "カードの説明", "`stale` にしない"):
                if word not in sec:
                    fail(failures, "change-prior", rel, f"missing-word={word}")
            rows = parse_return_table(sec)
            if len(rows) != 5:
                fail(failures, "change-prior", rel, f"return-table-rows want=5 got={len(rows)}")
            valid = set(zip(LANE_TITLES, BUTTON_LABELS))
            for i, (_what, stage_name, button) in enumerate(rows):
                if (stage_name, button) not in valid:
                    fail(failures, "change-prior", rel, f"return-table-row[{i}]")
    for stage in STAGES_WITH_CHANGE_PRIOR:
        if stage not in caps:
            continue
        if CHANGE_PRIOR_HEADING not in caps[stage][2]:
            fail(
                failures,
                "change-prior",
                cap_rel_path(cap_rel, stage),
                "missing-change-prior-ref",
            )


def check_handoff_note(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule handoff-note: later-stage considerations are left as handoffs."""
    if "rc-common" in caps:
        rel = cap_rel_path(cap_rel, "rc-common")
        body = caps["rc-common"][2]
        for word in ("handoffs", "for:", "from:", "note:", "date:"):
            if word not in body:
                fail(failures, "handoff-note", rel, f"missing-word={word}")
        if HANDOFF_HEADING not in headings_present(body):
            fail(failures, "handoff-note", rel, f"missing-heading={HANDOFF_HEADING}")
    for stage in STAGES_WITH_HANDOFF:
        if stage not in caps:
            continue
        if HANDOFF_HEADING not in caps[stage][2]:
            fail(failures, "handoff-note", cap_rel_path(cap_rel, stage), "missing-handoff-ref")


def check_user_override(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule user-override: the owner may proceed on their own judgment."""
    if "rc-common" not in caps:
        return
    rel = cap_rel_path(cap_rel, "rc-common")
    sec = section_body(caps["rc-common"][2], ADVANCE_GATE_HEADING) or ""
    for word in ("自分の判断で進める", "断らない", "`done` にしたり"):
        if word not in sec:
            fail(failures, "user-override", rel, f"missing-word={word}")


def check_bare_reference(
    root: Path, failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule bare-reference: a macro must sit inside a sentence that says why to read it."""
    targets = [(cap_rel_path(cap_rel, cid), body) for cid, (_p, _m, body) in caps.items()]
    nav = root / NAVIGATOR_REL
    parsed = parse_capability(nav) if nav.is_file() else None
    if parsed is not None:
        targets.append((NAVIGATOR_REL, parsed[1]))
    for rel, body in targets:
        if BARE_MACRO_RE.search(body):
            fail(failures, "bare-reference", rel, "bare-macro-line")


def check_read_first(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule read-first: each stage tells the reader what to read first, and why."""
    for stage in STAGE_ORDER:
        if stage not in caps:
            continue
        rel = cap_rel_path(cap_rel, stage)
        _p, meta, body = caps[stage]
        sec = section_body(body, READ_FIRST_HEADING)
        if sec is None:
            fail(failures, "read-first", rel, f"missing-heading={READ_FIRST_HEADING}")
            continue
        wants = ["{{capability:rc-common}}", "{{policy:rc-navigator}}"]
        if stage in STAGES_WITH_PERF_VP:
            wants.append("{{capability:rc-perf-viewpoints}}")
        for macro in wants:
            if macro not in sec:
                fail(failures, "read-first", rel, f"missing-ref={macro}")
        uses = normalize_tags(meta.get("uses_capabilities"))
        for cid in MACRO_CAP_RE.findall(sec):
            if cid not in uses:
                fail(failures, "read-first", rel, f"missing-uses={cid}")


def check_viewpoint_defs(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rules viewpoint-defined and viewpoint-sync: definitions live in the same file."""
    perf_labels: dict[str, str] = {}
    if "rc-perf-viewpoints" in caps:
        sec = section_body(caps["rc-perf-viewpoints"][2], "観点") or ""
        for vid, text in viewpoint_defs(sec):
            perf_labels[vid] = re.split(r"[:：]", text, maxsplit=1)[0].strip()
    for stage in STAGE_ORDER:
        rel = cap_rel_path(cap_rel, stage)
        prel = cap_rel_path(cap_rel, f"{stage}-proceed")
        stage_defs: dict[str, str] = {}
        if stage in caps:
            sec = section_body(caps[stage][2], "観点") or ""
            defs = viewpoint_defs(sec)
            if [v for v, _t in defs] != STAGE_VIEWPOINTS[stage]:
                fail(
                    failures,
                    "viewpoint-defined",
                    rel,
                    f"viewpoints want={STAGE_VIEWPOINTS[stage]} got={[v for v, _t in defs]}",
                )
            for vid, text in defs:
                stage_defs[vid] = text
                if len(text) < MIN_VIEWPOINT_DEF_LEN:
                    fail(failures, "viewpoint-defined", rel, f"missing-definition={vid}")
        proceed_id = f"{stage}-proceed"
        if proceed_id in caps:
            sec = section_body(caps[proceed_id][2], "観点") or ""
            for vid, text in viewpoint_defs(sec):
                if len(text) < MIN_VIEWPOINT_DEF_LEN:
                    fail(failures, "viewpoint-defined", prel, f"missing-definition={vid}")
                elif vid in stage_defs and stage_defs[vid] != text:
                    fail(failures, "viewpoint-sync", prel, f"definition-differs={vid}")
        for vid, text in stage_defs.items():
            label = perf_labels.get(vid)
            if vid in PERF_VIEWPOINT_IDS and label and label not in text:
                fail(failures, "viewpoint-sync", rel, f"label-missing={vid}")


def check_status_gloss(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule status-gloss: every stage explains the status and result values once."""
    for stage in STAGE_ORDER:
        if stage not in caps:
            continue
        sec = section_body(caps[stage][2], "決定ログに書くこと") or ""
        lines = [ln.strip() for ln in sec.splitlines() if ln.strip()]
        if not lines or lines[0] != STATUS_GLOSS:
            fail(failures, "status-gloss", cap_rel_path(cap_rel, stage), "gloss-missing-or-altered")


def check_proceed_log_guide(
    failures: list[str], cap_rel: str, caps: dict[str, tuple[Path, dict, str]]
) -> None:
    """Rule proceed-log-guide: proceed capabilities say where and what to read."""
    for stage in STAGE_ORDER:
        proceed_id = f"{stage}-proceed"
        if proceed_id not in caps:
            continue
        rel = cap_rel_path(cap_rel, proceed_id)
        sec = section_body(caps[proceed_id][2], PROCEED_GUIDE_HEADING)
        if sec is None:
            fail(failures, "proceed-log-guide", rel, f"missing-heading={PROCEED_GUIDE_HEADING}")
            continue
        if DECISION_LOG_PATH not in sec:
            fail(failures, "proceed-log-guide", rel, "missing-path")
        for key in PROCEED_READ_KEYS:
            if key not in sec:
                fail(failures, "proceed-log-guide", rel, f"missing-key={key}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--tags-output", default="")
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    failures: list[str] = []

    tpl_rel = ".kotoshiro/kanban/lane_templates.yaml"
    tpl_path = root / tpl_rel
    templates = {}
    if not tpl_path.is_file():
        fail(failures, "template-lanes", tpl_rel, "missing")
        fail(failures, "general-task-unchanged", tpl_rel, "missing")
    else:
        templates = yaml.safe_load(tpl_path.read_text(encoding="utf-8")) or {}
        templates = templates.get("templates") or {}

    rc = templates.get("requirement-change") or {}
    lanes = rc.get("lanes") or []
    if len(lanes) != 7:
        fail(
            failures,
            "template-lanes",
            tpl_rel,
            f"lane-count want=7 got={len(lanes)}",
        )
    else:
        for i, lane in enumerate(lanes):
            title = lane.get("title")
            if title != LANE_TITLES[i]:
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"title[{i}] want={LANE_TITLES[i]!r} got={title!r}",
                )
            allow = bool(lane.get("allowCardCreate", False))
            want_allow = i == 0
            if allow != want_allow:
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"allowCardCreate[{i}] want={want_allow} got={allow}",
                )
            next_lane = lane.get("nextLane")
            # Last lane: omit nextLane or leave empty. Literal "none" is NOT a
            # Kanban sentinel (board.resolveTemplateTransition treats it as a title).
            if i == 6:
                if next_lane not in (None, ""):
                    fail(
                        failures,
                        "template-lanes",
                        tpl_rel,
                        f"nextLane[{i}] want=empty got={next_lane!r}",
                    )
            else:
                want_next = LANE_TITLES[i + 1]
                if next_lane != want_next:
                    fail(
                        failures,
                        "template-lanes",
                        tpl_rel,
                        f"nextLane[{i}] want={want_next!r} got={next_lane!r}",
                    )
            coding_agent = lane.get("codingAgent")
            if coding_agent != "claude-code":
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"codingAgent[{i}] want='claude-code' got={coding_agent!r}",
                )
            model = lane.get("model")
            if model != EXPECTED_MODEL:
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"model[{i}] want={EXPECTED_MODEL!r} got={model!r}",
                )
            desc = lane.get("description")
            if desc != LANE_DESCRIPTIONS[i]:
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"description[{i}] mismatch",
                )
            if desc == BUTTON_DESCRIPTIONS[i]:
                fail(
                    failures,
                    "template-lanes",
                    tpl_rel,
                    f"description-equals-button[{i}]",
                )

    gt = templates.get("general-task") or {}
    gt_lanes = gt.get("lanes") or []
    gt_titles = [x.get("title") for x in gt_lanes]
    if gt_titles != GENERAL_TASK_TITLES:
        fail(
            failures,
            "general-task-unchanged",
            tpl_rel,
            f"titles want={GENERAL_TASK_TITLES} got={gt_titles}",
        )

    cap_rel = "prompts/manifest/code_content/capabilities"
    caps = load_rc_capabilities(root / cap_rel)

    check_navigator(root, failures)
    check_advance_and_commit(root, failures)
    check_forbidden_word(root, failures, tpl_rel, cap_rel)
    check_lane_events(failures, tpl_rel, lanes)
    check_button_text(root, failures, tpl_rel, cap_rel, caps, lanes)
    check_stage_table(root, failures)
    check_soft_order(root, failures, cap_rel, caps)
    check_change_prior(failures, cap_rel, caps)
    check_handoff_note(failures, cap_rel, caps)
    check_user_override(failures, cap_rel, caps)
    check_bare_reference(root, failures, cap_rel, caps)
    check_read_first(failures, cap_rel, caps)
    check_viewpoint_defs(failures, cap_rel, caps)
    check_status_gloss(failures, cap_rel, caps)
    check_proceed_log_guide(failures, cap_rel, caps)

    # lane-stage / lane-proceed / stage-order (skills come from laneEvents)
    seen_stages: list[str] = []
    if len(lanes) == 7:
        for i, lane in enumerate(lanes):
            tags = normalize_tags(lane.get("acsTags"))
            action = lane_action_button(lane) if isinstance(lane, dict) else None
            task_skills = (action or {}).get("skills") if action else None
            task = task_skills[0] if isinstance(task_skills, list) and task_skills else ""
            stage = tags[0] if len(tags) == 1 else (str(task) if task else "")
            expected = STAGE_ORDER[i]
            if tags != [expected]:
                fail(
                    failures,
                    "lane-stage",
                    tpl_rel,
                    f"acsTags[{i}] want=[{expected}] got={tags}",
                )
            if "baseline" in tags:
                fail(
                    failures,
                    "lane-stage",
                    tpl_rel,
                    f"acsTags[{i}] contains baseline",
                )
            if task != expected:
                fail(
                    failures,
                    "lane-stage",
                    tpl_rel,
                    f"action-skills[{i}] want={expected} got={task}",
                )
            proceed_id = f"{expected}-proceed"
            completion_ev = lane_completion(lane) if isinstance(lane, dict) else None
            cskills = (completion_ev or {}).get("skills") if completion_ev else None
            completion = cskills[0] if isinstance(cskills, list) and cskills else None
            if completion != proceed_id:
                fail(
                    failures,
                    "lane-proceed",
                    tpl_rel,
                    f"completion-skills[{i}] want={proceed_id} got={completion}",
                )
            if proceed_id not in caps:
                fail(
                    failures,
                    "lane-proceed",
                    f"{cap_rel}/{proceed_id}.md",
                    "missing",
                )
            else:
                _p, meta, _b = caps[proceed_id]
                if str(meta.get("id")) != proceed_id:
                    fail(
                        failures,
                        "lane-proceed",
                        f"{cap_rel}/{proceed_id}.md",
                        f"id want={proceed_id} got={meta.get('id')}",
                    )
                ptags = normalize_tags(meta.get("tags"))
                if expected not in ptags:
                    fail(
                        failures,
                        "lane-proceed",
                        f"{cap_rel}/{proceed_id}.md",
                        f"tags missing {expected} got={ptags}",
                    )
            if stage:
                seen_stages.append(stage)

        if sorted(seen_stages) != sorted(STAGE_ORDER) or len(set(seen_stages)) != 7:
            fail(
                failures,
                "lane-stage",
                tpl_rel,
                f"stage assignment not 1:1 got={seen_stages}",
            )

        # Order must respect STAGE_REQUIRES using the actual stage sequence on the board.
        for i, stage in enumerate(seen_stages):
            if stage not in STAGE_REQUIRES:
                continue
            prior = set(seen_stages[: i + 1])
            for req in STAGE_REQUIRES[stage]:
                if req not in prior:
                    fail(
                        failures,
                        "stage-order",
                        tpl_rel,
                        f"{stage} requires {req} before or in same lane",
                    )

    # part-exists
    for stage in STAGE_ORDER:
        rel = f"{cap_rel}/{stage}.md"
        if stage not in caps:
            fail(failures, "part-exists", rel, "missing")
            continue
        _p, meta, _b = caps[stage]
        if str(meta.get("id")) != stage:
            fail(failures, "part-exists", rel, f"id want={stage} got={meta.get('id')}")
        tags = normalize_tags(meta.get("tags"))
        if tags != [stage]:
            fail(failures, "part-exists", rel, f"tags want=[{stage}] got={tags}")

    for cid, want_tags in (
        ("rc-common", list(STAGE_ORDER)),
        ("rc-perf-viewpoints", PERF_VP_TAGS),
    ):
        rel = f"{cap_rel}/{cid}.md"
        if cid not in caps:
            fail(failures, "part-exists", rel, "missing")
            continue
        _p, meta, _b = caps[cid]
        tags = normalize_tags(meta.get("tags"))
        if sorted(tags) != sorted(want_tags):
            fail(
                failures,
                "part-exists",
                rel,
                f"tags want={want_tags} got={tags}",
            )

    # part-tags (file tags + tt output)
    for cid, (path, meta, _body) in caps.items():
        tags = normalize_tags(meta.get("tags"))
        if "baseline" in tags:
            fail(
                failures,
                "part-tags",
                str(path.relative_to(root)).replace("\\", "/"),
                "baseline-tag-present",
            )

    if not args.tags_output:
        fail(
            failures,
            "part-tags",
            "tt-prompt-tags",
            "tags-output-missing",
        )
    else:
        tags_path = Path(args.tags_output)
        if not tags_path.is_file():
            fail(failures, "part-tags", "tt-prompt-tags", "tags-output-missing")
        else:
            tags_text = tags_path.read_text(encoding="utf-8")
            tag_map = parse_tags_output(tags_text)
            for stage in STAGE_ORDER:
                if stage not in tag_map:
                    fail(
                        failures,
                        "part-tags",
                        "tt-prompt-tags",
                        f"missing-tag={stage}",
                    )
            baseline_entities = tag_map.get("baseline") or []
            for ent in baseline_entities:
                if ent.startswith("rc-"):
                    fail(
                        failures,
                        "part-tags",
                        "tt-prompt-tags",
                        f"baseline-contains={ent}",
                    )

    # part-sections / proceed-sections / viewpoint / reserved / lane-independent
    coverage: dict[str, set[str]] = {vp: set() for vp in TWELVE_VIEWPOINTS}
    requires_from_proceed: dict[str, list[str]] = {}

    for stage in STAGE_ORDER:
        rel = f"{cap_rel}/{stage}.md"
        if stage in caps:
            _p, _meta, body = caps[stage]
            present = headings_present(body)
            for h in STAGE_HEADINGS:
                if h not in present:
                    fail(failures, "part-sections", rel, f"missing-heading={h}")
            dialogue = section_body(body, DIALOGUE_HEADING)
            if dialogue is not None:
                subs = {m.group(1).strip() for m in SUBHEADING_RE.finditer(dialogue)}
                for h in DIALOGUE_SUBHEADINGS:
                    if h not in subs:
                        fail(failures, "part-sections", rel, f"missing-subheading={h}")
                hay = dialogue
                sub_matches = list(SUBHEADING_RE.finditer(dialogue))
                for si, sm in enumerate(sub_matches):
                    if sm.group(1).strip() == "次にお願いすること":
                        start = sm.end()
                        end = (
                            sub_matches[si + 1].start()
                            if si + 1 < len(sub_matches)
                            else len(dialogue)
                        )
                        hay = dialogue[start:end]
                        break
                # Spec 003 R6: gate branching in 次にお願いすること.
                if "工程を進める案内" not in hay and "満たしたとき" not in hay:
                    fail(
                        failures,
                        "part-sections",
                        rel,
                        "missing-advance-gate-branch",
                    )
                # Spec 002 R4: stages 0..5 must name the next stage button.
                if stage != "rc-summary":
                    idx = STAGE_ORDER.index(stage)
                    next_label = BUTTON_LABELS[idx + 1]
                    if next_label not in hay:
                        fail(
                            failures,
                            "part-sections",
                            rel,
                            "missing-next-button-label",
                        )

        proceed_id = f"{stage}-proceed"
        prel = f"{cap_rel}/{proceed_id}.md"
        if proceed_id not in caps:
            continue
        _p, meta, body = caps[proceed_id]
        present = headings_present(body)
        for h in PROCEED_HEADINGS:
            if h not in present:
                fail(failures, "proceed-sections", prel, f"missing-heading={h}")

        judge = section_body(body, "判定の手順")
        if judge is not None:
            if "undeterminable" not in judge and "判定不能" not in judge:
                fail(failures, "proceed-sections", prel, "missing-undeterminable-note")
            if "ファイル" not in judge and "存在" not in judge:
                fail(failures, "proceed-sections", prel, "missing-artifact-file-exists")

        agree_sec = section_body(body, AGREEMENT_HEADING)
        if agree_sec is not None:
            ids = bullet_ids(agree_sec)
            # also allow a single bare backtick line
            if not ids:
                m = re.search(r"`(always|on-concern|never)`", agree_sec)
                if m:
                    ids = [m.group(1)]
            if len(ids) != 1 or ids[0] != AGREEMENT[stage]:
                fail(
                    failures,
                    "proceed-sections",
                    prel,
                    f"agreement want={AGREEMENT[stage]} got={ids}",
                )

        req_sec = section_body(body, "前提の段階")
        req_ids: list[str] = []
        if req_sec is not None:
            if re.search(r"(?m)^\s*なし\s*$", req_sec) and not bullet_ids(req_sec):
                req_ids = []
            else:
                req_ids = bullet_ids(req_sec)
        requires_from_proceed[stage] = req_ids
        if sorted(req_ids) != sorted(STAGE_REQUIRES[stage]):
            fail(
                failures,
                "stage-requires",
                prel,
                f"requires want={STAGE_REQUIRES[stage]} got={req_ids}",
            )

        vp_sec = section_body(body, "観点")
        vp_ids: list[str] = []
        if vp_sec is not None:
            defs = viewpoint_defs(vp_sec)
            if re.search(r"(?m)^\s*なし\s*$", vp_sec) and not defs:
                vp_ids = []
            else:
                vp_ids = [vid for vid, _text in defs]
        if vp_ids != STAGE_VIEWPOINTS[stage]:
            fail(
                failures,
                "viewpoint-coverage",
                prel,
                f"viewpoints want={STAGE_VIEWPOINTS[stage]} got={vp_ids}",
            )
        for vp in vp_ids:
            if vp in coverage:
                coverage[vp].add(stage)

    if has_cycle(requires_from_proceed):
        fail(failures, "stage-requires", cap_rel, "cycle-detected")

    for vp in TWELVE_VIEWPOINTS:
        if not coverage[vp]:
            fail(
                failures,
                "viewpoint-coverage",
                cap_rel,
                f"viewpoint-unassigned={vp}",
            )

    # each viewpoint id must appear in the stage's own body (spec 004: no fallback)
    for stage, vps in STAGE_VIEWPOINTS.items():
        stage_body = caps[stage][2] if stage in caps else ""
        for vp in vps:
            if vp not in stage_body:
                fail(
                    failures,
                    "viewpoint-coverage",
                    f"{cap_rel}/{stage}.md",
                    f"viewpoint-text-missing={vp}",
                )

    for cid, (path, meta, body) in caps.items():
        rel = str(path.relative_to(root)).replace("\\", "/")
        mid = str(meta.get("id") or "")
        if mid.startswith("rc-") and mid.endswith("-completion"):
            fail(failures, "reserved-name", rel, f"id={mid}")
        if "レーン" in body or LANE_WORD_RE.search(body):
            fail(failures, "lane-independent", rel, "lane-word-in-body")

    if failures:
        print(f"rc_lanes_check_failed count={len(failures)}")
        return 1
    print("rc_lanes_check_ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
