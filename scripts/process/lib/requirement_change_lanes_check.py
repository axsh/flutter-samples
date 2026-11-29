#!/usr/bin/env python3
"""Validate requirement-change Kanban lanes and rc-* ACS entities (spec 000, 001)."""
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
LANE_DESCRIPTIONS = [
    "ボタンを押すと、Cardbot が改修の目的やお困りのことを順にお伺いし、要件を一緒に整理します。書きかけの状態でも始められます。",
    "ボタンを押すと、変えたい画面が目的に合っているかを Cardbot が調べ、より効果のありそうな画面があればご提案します。",
    "ボタンを押すと、成果を測る指標について、現在の数値・目標・測り方・測る期間の案を Cardbot がお出しします。",
    "ボタンを押すと、この改修で画面の表示が遅くならないかを Cardbot が見積もり、心配な点があればお知らせします。",
    "ボタンを押すと、ここまでに決めた内容で、Cardbot が変更の案と試作画面を作ります。数分かかります。",
    "試作画面へのご要望をコメントでお知らせください。ボタンを押すと、Cardbot がご要望を反映します。",
    "ボタンを押すと、ここまでに決めたことと、開発へ引き継ぐ内容を Cardbot がまとめます。",
]
# Action button label and description per lane (spec 001 R8). Kanban cannot seed
# these from YAML yet, so they are set by hand in Register Skills; the stage
# capability title/description carry the same text as the copy source.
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
STAGE_HEADINGS = ["前提", "すること", "観点", DIALOGUE_HEADING, "決定ログに書くこと"]
PROCEED_HEADINGS = [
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
    "言葉づかい",
    "項目の呼び方",
    "返信の形",
    "コメントから始まったとき",
]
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
) -> None:
    """Rule button-text: button wording is in the template comment and the stage capabilities."""
    tpl_path = root / tpl_rel
    tpl_text = tpl_path.read_text(encoding="utf-8") if tpl_path.is_file() else ""
    for i, stage in enumerate(STAGE_ORDER):
        label = BUTTON_LABELS[i]
        desc = BUTTON_DESCRIPTIONS[i]
        # The hand procedure for board creators lives in YAML comments.
        comment_lines = [x for x in tpl_text.splitlines() if x.lstrip().startswith("#")]
        if not any(label in x for x in comment_lines):
            fail(failures, "button-text", tpl_rel, f"comment-missing-label[{i}]")
        if not any(desc in x for x in comment_lines):
            fail(failures, "button-text", tpl_rel, f"comment-missing-description[{i}]")
        if stage not in caps:
            continue
        rel = f"{cap_rel}/{stage}.md"
        meta = caps[stage][1]
        if str(meta.get("title") or "") != label:
            fail(failures, "button-text", rel, f"title want={label!r} got={meta.get('title')!r}")
        got_desc = str(meta.get("description") or "").strip()
        if got_desc != desc:
            fail(failures, "button-text", rel, "description-mismatch")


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

    # laneEvents in YAML makes Kanban refuse CreateBoard (spec 001 R8-2).
    for tid, tpl in templates.items():
        for i, lane in enumerate((tpl or {}).get("lanes") or []):
            if isinstance(lane, dict) and "laneEvents" in lane:
                fail(failures, "no-lane-events", tpl_rel, f"template={tid} lane[{i}]")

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
    check_forbidden_word(root, failures, tpl_rel, cap_rel)
    check_button_text(root, failures, tpl_rel, cap_rel, caps)

    # lane-stage / lane-proceed / stage-order
    seen_stages: list[str] = []
    if len(lanes) == 7:
        for i, lane in enumerate(lanes):
            tags = normalize_tags(lane.get("acsTags"))
            task = lane.get("laneTaskCapability")
            # Prefer the lane's declared stage id for order checks.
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
                    f"laneTaskCapability[{i}] want={expected} got={task}",
                )
            proceed_id = f"{expected}-proceed"
            completion = lane.get("completionCapability")
            if completion != proceed_id:
                fail(
                    failures,
                    "lane-proceed",
                    tpl_rel,
                    f"completionCapability[{i}] want={proceed_id} got={completion}",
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

        proceed_id = f"{stage}-proceed"
        prel = f"{cap_rel}/{proceed_id}.md"
        if proceed_id not in caps:
            continue
        _p, meta, body = caps[proceed_id]
        present = headings_present(body)
        for h in PROCEED_HEADINGS:
            if h not in present:
                fail(failures, "proceed-sections", prel, f"missing-heading={h}")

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
            if re.search(r"(?m)^\s*なし\s*$", vp_sec) and not bullet_ids(vp_sec):
                vp_ids = []
            else:
                vp_ids = bullet_ids(vp_sec)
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

    # each viewpoint id must appear in stage body or rc-perf-viewpoints for i*
    perf_body = ""
    if "rc-perf-viewpoints" in caps:
        perf_body = caps["rc-perf-viewpoints"][2]
    for stage, vps in STAGE_VIEWPOINTS.items():
        stage_body = caps[stage][2] if stage in caps else ""
        for vp in vps:
            haystacks = [stage_body]
            if vp.startswith("i"):
                haystacks.append(perf_body)
            if not any(vp in h for h in haystacks):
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
