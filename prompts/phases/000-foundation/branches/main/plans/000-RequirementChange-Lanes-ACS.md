# 000-RequirementChange-Lanes-ACS

> **Source Specification**: `prompts/phases/000-foundation/branches/main/ideas/000-RequirementChange-Lanes-ACS.md`

## Goal Description

分解版の要件変更 Kanban テンプレート（7 レーン）と、段階単位の ACS capability（段階 7・共通 2・proceed 7）を本リポジトリに追加し、テンプレートと ACS の整合を確かめる検査を `scripts/process/build.sh` から毎回流す。

## User Review Required

None.

## Requirement Traceability

| Requirement (from Spec) | Implementation Point (Section/File) |
| :--- | :--- |
| R1 テンプレート `requirement-change`（7 レーン、codingAgent=claude-code / acsTags / laneTaskCapability / completionCapability / nextLane） | Proposed Changes > `.kotoshiro/kanban/lane_templates.yaml` |
| R1 `general-task` を変えない | 同ファイルで既存ブロックを維持。検査 `general-task-unchanged` |
| R2 段階の内容・観点の割り当て | 段階 capability 7 ファイル + `rc-perf-viewpoints.md`。検査 `viewpoint-coverage` |
| R3 段階の依存・前提の確かめ | proceed の「前提の段階」と段階 capability「前提」。検査 `stage-order` / `stage-requires` |
| R4 段階 capability・共通・タグ（baseline 無し） | `prompts/manifest/code_content/capabilities/rc-*.md`。検査 `part-exists` / `part-tags` / `part-sections` |
| R5 proceed capability（`-proceed`、見出し 6、合意の値） | `rc-*-proceed.md` 7 ファイル。検査 `lane-proceed` / `proceed-sections` / `reserved-name` |
| R6 決定ログの置き場所・構造・add/commit/push・ステージ確認 | `rc-common.md` の決まり。パス `prompts/requirement-change/decision-log.yaml` |
| R7 観点の 3 値・参照元が無いときの判定不能 | `rc-common.md` |
| R8 やり直し・履歴追記・ヒト待ち | `rc-common.md` と各段階の「すること」 |
| R9 追加要件で intake からやり直し | `rc-ui-review.md` |
| R10 レーン非依存・統合版への備え | 全 `rc-` capability 本文。検査 `lane-independent` |
| R11 統合の判断材料（4 指標を決定ログから数えられる形） | `rc-common.md` の runs / agreement の書き方 |
| R12 検査スクリプト + build.sh | `check_requirement_change_lanes.sh` / `requirement_change_lanes_check.py` / 自己試験 / `build.sh` |
| O1 集計スクリプト | 先送り（仕様どおり任意。今回実装しない） |
| 対象外（統合版・自己確認 skill・Kanban 変更・参照元データ・zip/GLU・push/PR） | 実装しない |

先送り: O1 のみ（仕様の任意要件）。未確認の backlog（cone・参照元）は仮の扱いのまま capability 本文に反映し、実装判断は増やさない。

## Proposed Changes

### scripts/process（検査・TDD 先）

#### [NEW] [scripts/process/lib/requirement_change_lanes_check.py](file://scripts/process/lib/requirement_change_lanes_check.py)

*   **Description**: `lane_templates.yaml` と `prompts/manifest/code_content/capabilities/rc-*.md` を読み、仕様の rule をすべて確かめる。
*   **Technical Design**:
    *   CLI: `python3 scripts/process/lib/requirement_change_lanes_check.py --repo-root DIR [--tags-output FILE]`
    *   `--tags-output` は入口シェルが `tt prompt tags` の標準出力を書いた一時ファイル。無ければ `part-tags` の tt 部分だけ失敗にする。
    *   依存: PyYAML。import できなければ終了コード 1 と `rule=python detail=pyyaml-missing`。
    *   違反ごとに 1 行: `rc_lanes_check_failed rule=<rule> file=<relpath> detail=<text>`
    *   最後の行: 違反 0 なら `rc_lanes_check_ok`、それ以外は `rc_lanes_check_failed count=<N>`
    *   終了コード: 違反があれば 1、無ければ 0。すべての違反を出してから終わる（最初の 1 件で止めない）。
*   **定数（計画に固定）**:

```python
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
GENERAL_TASK_TITLES = ["ドラフト", "調査", "実装中", "確認", "リリース", "完了"]
STAGE_REQUIRES = {
    "rc-intake": [],
    "rc-target-fit": ["rc-intake"],
    "rc-kpi": ["rc-target-fit"],
    "rc-perf": ["rc-target-fit"],
    "rc-ui-impl": ["rc-kpi", "rc-perf"],
    "rc-ui-review": ["rc-ui-impl"],
    "rc-summary": ["rc-ui-review"],
}
STAGE_VIEWPOINTS = {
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
PROCEED_HEADINGS = ["前提の段階", "観点", "必須の項目", "ヒトの合意", "成果物", "判定の手順"]
COMMON_TAGS = list(STAGE_ORDER)  # rc-common
PERF_VP_TAGS = ["rc-perf", "rc-ui-impl", "rc-ui-review"]
```

*   **Logic（rule ごと）**:
    *   `template-lanes`: `templates.requirement-change.lanes` がちょうど 7。各 `title` が `LANE_TITLES[i]`。`allowCardCreate` は先頭だけ true（欠落は false 扱い）。`nextLane` は i<6 なら `LANE_TITLES[i+1]`、最後は空（項目なし。文字列 `none` は不可）。各レーンの `codingAgent` が `claude-code`、`model` が `claude-opus-5`、`description` が LANE_DESCRIPTIONS[i]。
    *   `general-task-unchanged`: `templates.general-task.lanes` の title 列が `GENERAL_TASK_TITLES` と一致。
    *   `lane-stage`: 各レーンの `acsTags` が長さ 1 で `STAGE_ORDER[i]`。`baseline` を含まない。`laneTaskCapability == STAGE_ORDER[i]`。各段階 id がちょうど 1 レーンに現れる。
    *   `lane-proceed`: 各レーンの `completionCapability == f"{stage}-proceed"`。その md が存在し、frontmatter の `id` がその値で、`tags` にその段階の id を含む。
    *   `stage-order`: レーン順で段階を並べたとき、各段階の `STAGE_REQUIRES` の前提が、同じ位置かそれより前のレーンの段階集合に含まれる。
    *   `stage-requires`: 各 `*-proceed` の「前提の段階」見出し下のバッククォート id 集合が `STAGE_REQUIRES[stage]` と一致（空なら本文に「なし」のみ可）。有向グラフに循環が無い。
    *   `part-exists`: 各 `STAGE_ORDER` について `capabilities/{id}.md` があり frontmatter `id`/`tags` が段階 id。`rc-common.md` の tags が 7 段階すべて。`rc-perf-viewpoints.md` の tags が `PERF_VP_TAGS`。
    *   `part-tags`: すべての `rc-` で始まる capability の tags に `baseline` が無い。`--tags-output` があれば、出力に 7 段階タグが現れ、`baseline` 行の近傍に `rc-` が無いこと（実装は `tt prompt tags` の実出力形式に合わせてパース。タグ名だけの行、または空白区切りの一覧を許容）。
    *   `part-sections`: 各段階 capability 本文に `STAGE_HEADINGS` が `## ` 見出しとしてすべてある。
    *   `proceed-sections`: 各 proceed に `PROCEED_HEADINGS` すべて。`## ヒトの合意` の直下の唯一のバッククォート値が `AGREEMENT[stage]`。
    *   `viewpoint-coverage`: 各 proceed の「観点」が `STAGE_VIEWPOINTS[stage]` と一致。`a1`〜`a4`・`i1`〜`i4`・`u1`〜`u4` の 12 個が 1 つ以上の proceed に現れる。各 viewpoint id の文字列が、担当段階の capability 本文、または（`i*` なら）`rc-perf-viewpoints.md` 本文にある。
    *   `reserved-name`: `rc-` で始まる frontmatter `id` が `-completion` で終わらない。
    *   `lane-independent`: `rc-` で始まる capability の本文（frontmatter 除く）に部分文字列 `レーン` と、単語境界付きの `lane` / `Lane` / `LANE`（正規表現 `(?i)(?<![A-Za-z])lane(?![A-Za-z])`）が無い。
*   **Markdown 読み取り**: frontmatter は先頭の `---` … `---`。本文はそれ以降。見出し下の箇条書きは `- \`id\`` または `- id` を許容し、バッククォートがあれば中身を取る。

#### [NEW] [scripts/process/check_requirement_change_lanes.sh](file://scripts/process/check_requirement_change_lanes.sh)

*   **Description**: 入口。前提欠落は検査を飛ばさず失敗。
*   **Logic**:
    *   `set -euo pipefail`
    *   `--repo-root DIR`（無ければ `git rev-parse --show-toplevel`）。必須。
    *   `command -v python3 || command -v python` が無ければ `rc_lanes_check_failed rule=python … detail=python3-not-found` で exit 1。
    *   `command -v tt` が無ければ `rule=tt detail=tt-not-found` で exit 1。
    *   一時ファイルに `(cd "$REPO_ROOT" && tt prompt tags)` の出力を保存。失敗したら `rule=tt detail=tt-prompt-tags-failed` で exit 1。
    *   `python …/requirement_change_lanes_check.py --repo-root "$REPO_ROOT" --tags-output "$tmp"` を実行し、その終了コードを返す。

#### [NEW] [scripts/process/test/check_requirement_change_lanes_test.sh](file://scripts/process/test/check_requirement_change_lanes_test.sh)

*   **Description**: 仕様シナリオ 2 の壊し方 16 件 + 健全ツリー 1 件。
*   **Logic**:
    *   健全: 実装後のリポジトリ実体に対し `check_requirement_change_lanes.sh --repo-root "$REPO_ROOT"` が 0 で、出力に `rc_lanes_check_ok`。
    *   作業ディレクトリ: `mktemp -d "$REPO_ROOT/tmp/rc-lanes-test.XXXXXX"`。終了時削除。
    *   seed: 次をコピーする。
        *   `.kotoshiro/kanban/lane_templates.yaml`
        *   `prompts/manifest/code_content/capabilities/rc-*.md`（該当すべて）
        *   `scripts/process/lib/requirement_change_lanes_check.py`
        *   `scripts/process/check_requirement_change_lanes.sh`
        *   `prompts/manifest/project.yaml` と schemas が tt に要る場合は、健全ケースは実リポジトリを使い、壊しケースは Python を直接 `--repo-root` に壊したツリーを渡す。壊しケースで `tt prompt tags` が要る rule（`part-tags`）は、tags-output を固定フィクスチャ（7 タグ + baseline）で渡すか、Python を `--tags-output` 付きで直接呼ぶ。
    *   壊しケース（各々非 0 かつ `rule=<名>` を含む）。仕様シナリオ番号対応:
        1. `requirement-change` の lanes から末尾を 1 つ削除 → `template-lanes`
        2. 先頭レーンの `nextLane` を 2 つ先の title に変更 → `template-lanes`
        3. `UI実装` レーンを `KPIと測定の確定` より前へ並べ替え → `stage-order`
        4. あるレーンの `acsTags` に `baseline` を追加 → `lane-stage`
        5. あるレーンの `laneTaskCapability` を別段階 id に → `lane-stage`
        6. あるレーンの `completionCapability` を別段階の proceed に → `lane-proceed`
        7. `rc-kpi-proceed.md` の tags を `rc-perf` のみに → `lane-proceed`
        8. `rc-kpi.md` を削除 → `part-exists`
        9. `rc-intake.md` の tags に `baseline` を追加 → `part-tags`
        10. `rc-target-fit-proceed.md` の「観点」から `a3` を削除 → `viewpoint-coverage`
        11. `rc-kpi-proceed.md` の「ヒトの合意」を `never` に → `proceed-sections`
        12. `rc-intake-proceed.md` の「前提の段階」に `rc-summary` を追加 → `stage-requires`
        13. `rc-intake-proceed.md` から「成果物」見出しとその節を削除 → `proceed-sections`
        14. `rc-kpi.md` の frontmatter `id` を `rc-kpi-completion` に変更（ファイル名はそのままでも可）→ `reserved-name`
        15. `rc-intake.md` 本文に「次のレーンへ進める」を追記 → `lane-independent`
        16. `general-task` の lanes から 1 つ削除 → `general-task-unchanged`
    *   各ケースは seed から独立に複製して mutate する。

#### [MODIFY] [scripts/process/build.sh](file://scripts/process/build.sh)

*   **Description**: form_app 検査の後に要件変更レーン検査と自己試験を呼ぶ。
*   **Logic**:
    *   関数 `check_requirement_change_lanes()`:
        *   `bash "$PROJECT_ROOT/scripts/process/check_requirement_change_lanes.sh" --repo-root "$PROJECT_ROOT"`
        *   `bash "$PROJECT_ROOT/scripts/process/test/check_requirement_change_lanes_test.sh"`
        *   失敗時 `FAILED=true` して return 1
    *   `main` で `check_form_app_android || true` の次に `check_requirement_change_lanes || true`（既存の form_app と同じく関数内で `FAILED` を立て、main 末尾で判定）。
    *   ヘルプ文に要件変更レーン検査を追記。

### Kanban テンプレート

#### [MODIFY] [.kotoshiro/kanban/lane_templates.yaml](file://.kotoshiro/kanban/lane_templates.yaml)

*   **Description**: `general-task` は変更せず、`requirement-change` を追加する。
*   **Logic**: `templates` に次を追加する（仕様どおり。一字一句この YAML）。

```yaml
  requirement-change:
    title: Requirement change (decomposed)
    description: Seven-lane workflow for light requirement changes. Each lane runs one stage; acsTags name the stage.
    lanes:
      - title: 要件登録
        allowCardCreate: true
        codingAgent: claude-code
        model: claude-opus-5
        description: ビジネス要件から目的・課題・対象画面・改修内容・KPI を構造化し、欠けを補う。
        acsTags: [rc-intake]
        laneTaskCapability: rc-intake
        completionCapability: rc-intake-proceed
        nextLane: 目的と改修対象の照合
      - title: 目的と改修対象の照合
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: 目的の指標と改修対象の画面を画面遷移・統計に照らし、対象を確定する。
        acsTags: [rc-target-fit]
        laneTaskCapability: rc-target-fit
        completionCapability: rc-target-fit-proceed
        nextLane: KPIと測定の確定
      - title: KPIと測定の確定
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: KPI の現状値・目標・測定方法・期間を提案し、ヒトの合意を記録する。
        acsTags: [rc-kpi]
        laneTaskCapability: rc-kpi
        completionCapability: rc-kpi-proceed
        nextLane: 性能リスクの見積もり
      - title: 性能リスクの見積もり
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: 確定した改修対象について性能観点（呼び出し・データ量・ピーク・共通部品）を見積もる。
        acsTags: [rc-perf]
        laneTaskCapability: rc-perf
        completionCapability: rc-perf-proceed
        nextLane: UI実装
      - title: UI実装
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: ソースの修正案とプロトタイプ画面案を作り、i1・i2 を確かめ直す。
        acsTags: [rc-ui-impl]
        laneTaskCapability: rc-ui-impl
        completionCapability: rc-ui-impl-proceed
        nextLane: UIプロトタイプ確認
      - title: UIプロトタイプ確認
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: ヒトの追加指示を反映し、要件が変わる場合は構造化からのやり直しを提案する。
        acsTags: [rc-ui-review]
        laneTaskCapability: rc-ui-review
        completionCapability: rc-ui-review-proceed
        nextLane: 検討内容まとめ
      - title: 検討内容まとめ
        allowCardCreate: false
        codingAgent: claude-code
        model: claude-opus-5
        description: 決定ログから検討内容・方針・次工程への申し送りをまとめる。
        acsTags: [rc-summary]
        laneTaskCapability: rc-summary
        completionCapability: rc-summary-proceed
```

### ACS capabilities（共通）

すべての `rc-` capability について:

*   `apiVersion: agent.meta/v1`、`kind: capability`、`body: inline`
*   本文は日本語。本文に「レーン」「lane」（英単語）を書かない（検査 `lane-independent`）。
*   `baseline` タグを付けない。
*   `uid` は下表の固定値（一度入れたら変えない）。

| id | uid |
| :--- | :--- |
| `rc-common` | `f3480c6a-43e2-4a0f-a5a8-3c597df23815` |
| `rc-perf-viewpoints` | `06de63f4-1773-4143-ac23-cc0ab79d15f1` |
| `rc-intake` | `94d5e6a2-6766-4856-af9c-390fa68d97f8` |
| `rc-target-fit` | `d6804e07-8a3c-48fa-b52f-c7f19577692c` |
| `rc-kpi` | `8e1ad0d4-4ad6-424a-b1d6-02e3544b46f1` |
| `rc-perf` | `7e79faad-8d20-435f-ad76-f3ed96fdc892` |
| `rc-ui-impl` | `e4c4b677-1daf-4708-bb3f-754f1bcd22bc` |
| `rc-ui-review` | `8d64b10d-406b-44e7-8f8b-62380fe3ee45` |
| `rc-summary` | `985829ab-ebb8-4ceb-a15d-15751e3c4abd` |
| `rc-intake-proceed` | `9cd21049-2d36-4b50-bb55-3f1c423d58e2` |
| `rc-target-fit-proceed` | `0bebf178-80c1-40db-a686-9145782f4214` |
| `rc-kpi-proceed` | `14d203c3-b049-4b2d-af32-e699a6fd7e13` |
| `rc-perf-proceed` | `381e3f28-c41b-4d51-8e26-d9f0fe93f83e` |
| `rc-ui-impl-proceed` | `8e3138c9-8ddb-4128-b3fa-5f3fbd475ed0` |
| `rc-ui-review-proceed` | `61a4151e-dcbc-4ada-9a43-f99406d67a7a` |
| `rc-summary-proceed` | `042e452f-942f-4b5f-9d58-eb2bc2c4a71f` |

#### [NEW] [prompts/manifest/code_content/capabilities/rc-common.md](file://prompts/manifest/code_content/capabilities/rc-common.md)

*   **tags**: 7 段階すべて（`rc-intake` … `rc-summary`）
*   **uses_capabilities**: 無し
*   **title**: 要件変更の共通の決まり
*   **Logic（本文に含める内容）**:
    1. **決定ログのパス**: 作業ツリーの `prompts/requirement-change/decision-log.yaml`（固定）。無ければ初回に作る。
    2. **カード id**: `tmp/cardbot/card-description.md` の frontmatter `cardId` を読み、`card_id` に書く。読めなければ空文字のままヒトに報告する。
    3. **スキーマ（初回作成時この形）**:

```yaml
version: 1
card_id: ""
requirement:
  purpose: ""
  problem: ""
  business_requirements: []
  target_screens: []
  change_summary: ""
  kpi_name: ""
stages: {}
agreed:
  confirmed_target_screens: []
  kpi_baseline: ""
  kpi_target: ""
  measurement_method: ""
  measurement_period: ""
```

    4. **段階ブロックの形**（`stages.<stage_id>`）:

```yaml
status: not-started   # not-started | needs-human | done | stale
viewpoints: {}        # <id>: { result: ok|concern|undeterminable, evidence: "", sources: [] }
proposals: []
agreement: { decision: "", note: "", at: "" }  # accepted | changed | rejected
runs: []              # { started_at, ended_at, trigger: first|upstream-change|human-edit }
```

    5. **観点の結果**: `ok`（問題なし）/ `concern`（懸念あり）/ `undeterminable`（判定不能）のみ。参照元が無い・場所が設定に無いときは `undeterminable` とし、足りない参照元を `evidence` に書く。数値や遷移を推測で作らない。
    6. **参照元の場所**: 設定（環境変数またはリポジトリ内の設定ファイル）から受け取る。本文に顧客データのパスや中身を書かない。
    7. **前提の確かめ**: ジョブ開始時に決定ログを読む。この段階の `STAGE_REQUIRES` に挙がる各段階が `status: done` でなければ作業しない。足りない段階の id をヒトに報告して終わる。`stale` も完了扱いしない。
    8. **古い化**: ある段階の結果を変えたら、その段階を前提にする後続（直接・間接）の `status` をすべて `stale` にする。
    9. **やり直し**: 同じ段階を再実行するときは、既存の viewpoints / proposals / agreement を消さず、`runs` に 1 行足す。`trigger` は初回 `first`、前提変化後のやり直し `upstream-change`、ヒトの修正によるやり直し `human-edit`。
    10. **ヒト待ち**: 合意が必要なのに未記録なら `status: needs-human` にして終わり、次のジョブで合意を記録して続ける。
    11. **コミット**: 決定ログを書くたびに `git add prompts/requirement-change/decision-log.yaml` → ステージされたことを `git diff --cached --name-only` 等で確かめる → ステージされていなければヒトに報告して終わる → `git commit` → `git push`。Kanban の代わりのコミットには頼らない。
    12. **報告**: `concern` と `undeterminable` の観点は、ヒトへの報告に必ず含める。
    13. **統合の判断材料**: `agreement.decision` が `changed`/`rejected` の回数、`runs[].trigger == upstream-change` の回数、`needs-human` から `agreement.at` までの時間、`runs` の件数を、決定ログから数えられる形を崩さない。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-perf-viewpoints.md](file://prompts/manifest/code_content/capabilities/rc-perf-viewpoints.md)

*   **tags**: `rc-perf`, `rc-ui-impl`, `rc-ui-review`
*   **Logic**: イの観点定義を本文に書く（id 文字列が検査で拾えること）。
    *   `i1` 呼び出し回数の増加: API 呼び出し数や取得データ量の増加で表示が遅くならないか。
    *   `i2` 画像・データ量: 追加画像や表示件数が読み込みを延ばさないか。
    *   `i3` ピーク時の負荷: 集中時間帯の流量でサーバ・連携先に過度な負荷がかからないか。
    *   `i4` 共通部品への影響: 改修部品・API を使う他画面への性能悪化の波及。
    *   **見積もり**（`rc-perf`）: 確定した改修対象と要件から、ソースの依存・流量・性能基準を照らして結果を出す。修正案が無くても見積もりでよい。
    *   **確かめ直し**（`rc-ui-impl` / `rc-ui-review`）: ソース修正案とプロトタイプに対して `i1`・`i2` を再評価する。`i3`・`i4` は修正案で変わったときだけ更新する。

### ACS capabilities（段階）

各段階ファイルは frontmatter の `id`/`tags` を段階 id にし、`uses_capabilities` に `rc-common` を入れる。性能系 3 つはさらに `rc-perf-viewpoints` を入れる。本文は次の 5 見出しをこの順で持つ: `## 前提` / `## すること` / `## 観点` / `## ヒトへの報告` / `## 決定ログに書くこと`。冒頭で `{{capability:rc-common}}`（性能系は `{{capability:rc-perf-viewpoints}}` も）を参照してよい。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-intake.md](file://prompts/manifest/code_content/capabilities/rc-intake.md)

*   **前提**: なし（決定ログが無ければ新規作成）。
*   **すること**: ビジネス要件の文章から `purpose` / `problem` / `business_requirements` / `target_screens` / `change_summary` / `kpi_name` を抽出。欠け・曖昧さを指摘。ヒトの追加入力があれば反映。
*   **観点**:
    *   `requirement-what`: どの画面にどんな改修かが具体的か。
    *   `requirement-why`: なぜ必要かが書かれているか。
    *   `u1`: 目的に対応する KPI が 1 つに定まっているか。定まっていなければ指摘（この段階では現状値の取得はしない）。
*   **ヒトへの報告**: 抽出結果、欠け、上記観点の結果。
*   **決定ログに書くこと**: `requirement.*` の各項目、上記 3 観点の結果、`runs` 追記。必須が揃い観点結果が付いたら `status: done`、欠けがあれば `needs-human`。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-target-fit.md](file://prompts/manifest/code_content/capabilities/rc-target-fit.md)

*   **前提**: `rc-intake` が `done`。
*   **すること**: 目的の指標と改修対象画面を、画面遷移知識と統計データに照らす。対象を変えるべきなら代案を `proposals` に出す。ヒトの合意指示を `agreement` に記録し、受け入れた画面を `agreed.confirmed_target_screens` と `requirement.target_screens` に反映。対象が変わったら後続を `stale` にする。
*   **観点**: `a1` 目的と対象画面の整合 / `a2` 改修画面の流入量 / `a3` 離脱ポイントの位置（深い階層だけ直そうとしているなら手前の離脱画面の改修を提案）。
*   **ヒトへの報告**: 3 観点の結果、代案、合意の要請。
*   **決定ログに書くこと**: viewpoints `a1`〜`a3`、proposals、agreement、confirmed_target_screens、runs。合意が無ければ `needs-human`。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-kpi.md](file://prompts/manifest/code_content/capabilities/rc-kpi.md)

*   **前提**: `rc-target-fit` が `done`。
*   **すること**: KPI の現状値・過去推移を参照元から取得（無ければ判定不能）。目標値・測定方法・期間を提案し、ヒト合意後に `agreed.kpi_*` へ書く。
*   **観点**: `u2` 現状値 / `u3` 目標状態の妥当性 / `u4` 測定方法と期間 / `a4` 効果の測定可能性（基準値と測定方法があるか。`u2`・`u4` と同確認のためこの段階で一度だけ）。
*   **決定ログに書くこと**: viewpoints、proposals、agreement、agreed の KPI 4 項目、runs。合意無ければ `needs-human`。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-perf.md](file://prompts/manifest/code_content/capabilities/rc-perf.md)

*   **前提**: `rc-target-fit` が `done`。
*   **すること**: 確定した改修対象について `rc-perf-viewpoints` の見積もり手順で `i1`〜`i4` を評価。懸念（`concern`）が 1 つでもあればヒトが進めるか決めるまで `needs-human`。懸念が無ければ合意無しで `done` 可。
*   **観点**: `i1` `i2` `i3` `i4`（定義は共通ファイル）。
*   **決定ログに書くこと**: viewpoints、必要なら agreement（`on-concern`）、runs。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-ui-impl.md](file://prompts/manifest/code_content/capabilities/rc-ui-impl.md)

*   **前提**: `rc-kpi` と `rc-perf` が両方 `done`。
*   **すること**: ソース修正案とプロトタイプ画面案を作成（作業ツリー上の適切なパスに残す。パスは決定ログの proposals か stages 配下のメモに記録）。修正案に対し `i1`・`i2` を確かめ直す。
*   **観点**: `i1` `i2`（確かめ直し）。
*   **決定ログに書くこと**: 成果物の場所・要約、viewpoints、runs。`status: done`（ヒト合意は不要）。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-ui-review.md](file://prompts/manifest/code_content/capabilities/rc-ui-review.md)

*   **前提**: `rc-ui-impl` が `done`。
*   **すること**: ヒトの追加指示を修正案へ反映し `i1`・`i2` を再確認。指示が目的・対象画面・KPI のどれかを変えるなら、`rc-intake` からやり直すよう提案し、この段階では要件を書き換えない。変えない見た目調整などは本段階内で修正。ヒトの確認合意を記録。
*   **観点**: `i1` `i2`。
*   **決定ログに書くこと**: 更新した成果物、viewpoints、agreement、runs。合意無ければ `needs-human`。

#### [NEW] [prompts/manifest/code_content/capabilities/rc-summary.md](file://prompts/manifest/code_content/capabilities/rc-summary.md)

*   **前提**: `rc-ui-review` が `done`。
*   **すること**: 決定ログ全体から検討内容・方針・次工程への申し送りを文章にまとめ、成果物として作業ツリーに残す（例: 同ディレクトリの summary ファイル、または決定ログ隣接。本文に「レーン」と書かない）。合意済み KPI・測定方法を申し送りに含める。
*   **観点**: なし（見出し「観点」は置き、「なし」と書く。proceed 側の観点リストは空）。
*   **決定ログに書くこと**: 成果物パス、runs、`status: done`。

### ACS capabilities（proceed）

各ファイル: `id: <stage>-proceed`、`tags: [<stage>]`。本文見出し 6 つ。判定手順は仕様どおり次をすべて満たすとき `complete`、欠けは `incomplete`。「判定不能」「懸念あり」は結果として認め、`complete` 時は `missing_items` に注記する。質の再評価はしない。

| 段階 | 前提の段階 | 観点 | 必須の項目 | ヒトの合意 | 成果物 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `rc-intake` | なし | `requirement-what` `requirement-why` `u1` | `purpose` `problem` `business_requirements` `target_screens` `change_summary` `kpi_name` | `never` | `check-report` |
| `rc-target-fit` | `rc-intake` | `a1` `a2` `a3` | `confirmed_target_screens` | `always` | `check-report` |
| `rc-kpi` | `rc-target-fit` | `u2` `u3` `u4` `a4` | `kpi_baseline` `kpi_target` `measurement_method` `measurement_period` | `always` | `check-report` |
| `rc-perf` | `rc-target-fit` | `i1` `i2` `i3` `i4` | なし | `on-concern` | `check-report` |
| `rc-ui-impl` | `rc-kpi` `rc-perf` | `i1` `i2` | なし | `never` | `source-change-proposal` `prototype-screens` |
| `rc-ui-review` | `rc-ui-impl` | `i1` `i2` | なし | `always` | `source-change-proposal` `prototype-screens` |
| `rc-summary` | `rc-ui-review` | なし | なし | `never` | `summary` `handover-notes` |

#### [NEW] 7 ファイル `rc-<stage>-proceed.md`

*   **例（`rc-target-fit-proceed`）**: 仕様のサンプルと同じ見出し構造。他 6 つは上表の値で埋める。「必須の項目」「成果物」が空のときは「なし」と書く。「前提の段階」が空のときは「なし」。
*   **判定の手順**（全 proceed 共通の番号付き手順を本文に書く）:
    1. 決定ログの前提の段階が、どれも完了で、古くないことを確かめる。
    2. 観点のそれぞれに結果があることを確かめる。結果の中身は評価し直さない。
    3. 必須の項目が埋まっていることを確かめる。
    4. ヒトの合意が要る場合（`always`、または `on-concern` かつ concern の観点あり）、合意と時刻が記録されていることを確かめる。
    5. 成果物があることを確かめる。
    6. すべて揃っていれば complete。「判定不能」や「懸念あり」は欠けではなく注記。
    7. 1 つでも欠けていれば incomplete とし、欠けを挙げる。

## Step-by-Step Implementation Guide

1. **自己試験のスケルトン（レッド）**:
    *   `scripts/process/lib/requirement_change_lanes_check.py` に CLI と「未実装なら常に失敗」でもよい最小骨格を置くか、自己試験だけ先に置き、検査本体が無い状態で自己試験が失敗することを確認する。
    *   `scripts/process/test/check_requirement_change_lanes_test.sh` を書き、健全ケースが失敗（テンプレートや capability が未追加）することを確認する。
2. **検査本体**:
    *   `requirement_change_lanes_check.py` に全 rule を実装する。
    *   `check_requirement_change_lanes.sh` を実装する。
3. **テンプレート追加**:
    *   `.kotoshiro/kanban/lane_templates.yaml` に `requirement-change` を追加する（`general-task` は触らない）。
4. **共通 capability**:
    *   `rc-common.md` と `rc-perf-viewpoints.md` を作成する。
5. **段階 capability 7**:
    *   `rc-intake.md` … `rc-summary.md` を作成する（見出し 5、uses_capabilities、uid 固定）。
6. **proceed capability 7**:
    *   上表どおり作成する。本文に「レーン」「lane」を入れない。
7. **自己試験の壊しケース**:
    *   シナリオ 2 の 16 件をすべて通す。
8. **build.sh 接続**:
    *   `check_requirement_change_lanes` 関数を追加し `main` から呼ぶ。
9. **出力不変の確認**:
    *   `tt prompt update --target cursor` / `codex` / `antigravity`（タグ指定なし）を実行し、`.cursor/` `.codex/` `.agent/` に差分が無いことを確認する。
10. **Verification Plan を実行する**（下記）。

## Verification Plan

### Automated Verification

1. **Build & Unit / 宣言検査**:
    ```bash
    ./scripts/process/build.sh
    ```
    *   ログに `rc_lanes_check_ok` があること。
    *   自己試験が `ALL` 成功で終わること。
    *   パイプライン全体が PASSED で終わること。

2. **検査の単独実行**:
    ```bash
    ./scripts/process/check_requirement_change_lanes.sh --repo-root .
    ./scripts/process/test/check_requirement_change_lanes_test.sh
    ```

3. **Integration Tests**:
    *   本変更では `./scripts/process/integration_test.sh` を主検証に使わない。理由: `tests/go.mod` が無くスクリプトが実質何も流さない。カテゴリ指定にも対応していない。検証対象は YAML/Markdown の静的整合であり、Go 統合試験の対象外である。

4. **E2E Tests**:
    *   `tests/` 配下への E2E 追加は行わない。理由: 新機能の実行時本体は Kanban Agent VM 上のジョブと Soft proceed であり、本リポジトリにその E2E ハーネス（`tests/agentservice_e2e_test.go` 等）が無い。自動で担保するのはテンプレートと ACS の静的検査（R12）までである。ジョブの対話は仕様シナリオ 4〜13 の受け入れで行う。

5. **baseline 出力不変**:
    ```bash
    tt prompt update --target cursor
    tt prompt update --target codex
    tt prompt update --target antigravity
    git status --short .cursor .codex .agent
    ```
    *   差分が無いこと。

### テスト項目設計（ボトムアップ）とセルフレビュー

| 順序 | 試験 | 層 | 仕様シナリオ |
| :--- | :--- | :--- | :--- |
| 1 | Python rule 単位（自己試験の各壊し） | 単体に相当 | 2-1〜2-16 |
| 2 | 健全ツリーで全 rule 成功 | 統合（ファイル群） | 1 |
| 3 | `build.sh` 経由 | パイプライン | 1 |
| 4 | `tt prompt update` 差分無し | 設定反映 | 3 |

観点チェックリスト（testing-rules §8.3）:

| # | 観点 | 本計画での扱い |
| :--- | :--- | :--- |
| 1 | 正常系 | 健全ツリー → `rc_lanes_check_ok` |
| 2 | 異常系・境界 | 壊し 16 件が各 rule で失敗 |
| 3 | 外部連携 | `tt prompt tags` 必須。欠落で失敗 |
| 4 | データの一貫性 | lane の id と capability frontmatter / 本文見出しの相互一致 |
| 5 | 状態遷移 | 静的定義のため対象外（決定ログの実行時遷移は受け入れ） |
| 6 | 設定・構成の反映 | `acsTags` と tags、baseline 非混入 |
| 7 | 副作用 | `tt prompt update` 後に baseline 出力差分無し |

セルフレビュー（§8.4）:

1. **網羅性**: R1〜R5・R10・R12 の静的要件は rule 表と壊し 16 件で覆う。R6〜R9・R11 は capability 本文への記載と見出し検査まで（仕様のテスト項目表どおり）。足りると判断する。
2. **証拠の十分性**: 各壊しは `rule=` 文字列と非 0 終了を要求する。
3. **迂回排除**: `laneTaskCapability` と `completionCapability` と tags を別 rule で見る。本文のレーン語も独立 rule。
4. **依存関係**: 壊し試験は検査本体の成功に依存。健全試験を壊しより先に書くが、実装順序は検査 → 定義追加でレッドからグリーンへ。

### 総合判定（Verification 完了後に実施・記録）

testing-rules §9 に従い、全自動試験成功後に次を計画書末尾またはウォークスルーへ記入する。

*   スキップ・WARN の有無
*   部分エラーの有無
*   偽成功（検査を通すだけの空 capability）が無いか（見出しと viewpoint id の実在を rule が要求していることで緩和）
*   `tt prompt tags` が実際に使われたか
*   単独で自己試験を再実行して同結果か
*   新機能（テンプレート・ACS・検査）に対する項目が揃っているか

判定フォーマットは testing-rules §9.3 の「総合判定結果」を用いる。

## Documentation

`prompts/specifications` 配下に既存ドキュメントは無い（ディレクトリ空）。本計画で更新する仕様ドキュメントは無し。

実装後に遠方知識を記録する対象候補: 新しい Kanban テンプレート、`rc-*` ACS タグ群、検査スクリプトの配置と `build.sh` 接続。
