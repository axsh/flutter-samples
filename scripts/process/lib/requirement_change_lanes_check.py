#!/usr/bin/env python3
"""Validate requirement-change Kanban lanes and rc-* ACS capabilities (spec 000)."""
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
    "ビジネス要件から目的・課題・対象画面・改修内容・KPI を構造化し、欠けを補う。",
    "目的の指標と改修対象の画面を画面遷移・統計に照らし、対象を確定する。",
    "KPI の現状値・目標・測定方法・期間を提案し、ヒトの合意を記録する。",
    "確定した改修対象について性能観点（呼び出し・データ量・ピーク・共通部品）を見積もる。",
    "ソースの修正案とプロトタイプ画面案を作り、i1・i2 を確かめ直す。",
    "ヒトの追加指示を反映し、要件が変わる場合は構造化からのやり直しを提案する。",
    "決定ログから検討内容・方針・次工程への申し送りをまとめる。",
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
    "rc-intake": "never",
    "rc-target-fit": "always",
    "rc-kpi": "always",
    "rc-perf": "on-concern",
    "rc-ui-impl": "never",
    "rc-ui-review": "always",
    "rc-summary": "never",
}
STAGE_HEADINGS = ["前提", "すること", "観点", "ヒトへの報告", "決定ログに書くこと"]
PROCEED_HEADINGS = [
    "前提の段階",
    "観点",
    "必須の項目",
    "ヒトの合意",
    "成果物",
    "判定の手順",
]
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
        em = re.match(r"^-\s+\w+\s+(\S+)", line)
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

        proceed_id = f"{stage}-proceed"
        prel = f"{cap_rel}/{proceed_id}.md"
        if proceed_id not in caps:
            continue
        _p, meta, body = caps[proceed_id]
        present = headings_present(body)
        for h in PROCEED_HEADINGS:
            if h not in present:
                fail(failures, "proceed-sections", prel, f"missing-heading={h}")

        agree_sec = section_body(body, "ヒトの合意")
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
