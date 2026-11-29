# 002-LaneEvents-And-ACS-Recheck

> **Source Specification**: `prompts/phases/000-foundation/branches/main/ideas/002-LaneEvents-And-ACS-Recheck.md`

## Goal Description

Kanban が `lane_templates.yaml` の `laneEvents` を受け付けるようになった前提で、要件変更ボードのボタン定義を YAML へ移し、レーンの説明・capability の説明・`rc-navigator` を、文書が述べる役割分担と振る舞いに合わせる。検査と自己試験も合わせる。

## User Review Required

None.

仕様の作成時に登録した仮の決定（利用中の環境が `laneEvents` を受け付けるか）と確認事項（Inquiry Agent）は、実装の判断を止めない。R1 だけを別コミットにし、受け付けない版だったときに戻せる形にする。

## Requirement Traceability

| Requirement (from Spec) | Implementation Point (Section/File) |
| :--- | :--- |
| R1 `laneEvents` でボタンを定義する。省略形キーを削除。手作業コメントを短い注記に | `.kotoshiro/kanban/lane_templates.yaml`。検査 `lane-events`・`lane-stage`・`lane-proceed`・`button-text`。コミット 1 |
| R2 段階 capability の `description` をエージェント向けに。`title` は維持 | `rc-intake.md` ほか 6 ファイル。検査 `button-text`。コミット 2 |
| R3 レーンの説明を工程の目的（3 文）に | `lane_templates.yaml` の `description`。検査 `template-lanes`。コミット 2 |
| R4 次の工程で押すボタンを案内する。「工程とボタン」表 | `rc-navigator.md`、段階 capability 6 件、`rc-summary.md`。検査 `stage-table`・`part-sections`。コミット 2 |
| R5 「カードの動き方」を `rc-navigator` に。`rc-common` の前提案内 | `rc-navigator.md`、`rc-common.md`。検査 `navigator-policy`。コミット 2 |
| R6 検査と自己試験 | `requirement_change_lanes_check.py`、`check_requirement_change_lanes_test.sh` |
| O1 了承用の 2 つ目のボタン | 実装しない |
| 対象外（Inquiry、policy 読込、レーン名・agent・model・acsTags・nextLane、決定ログ） | 実装しない |

## Proposed Changes

### scripts/process（検査。先に直し、失敗を確かめる）

#### [MODIFY] [scripts/process/test/check_requirement_change_lanes_test.sh](file://scripts/process/test/check_requirement_change_lanes_test.sh)

*   **Description**: 自己試験を仕様 002 に合わせる。ヘッダコメントを `spec 000, 001, and 002` にする。
*   **Logic**:
    *   削除する壊し方: `lane-events`（旧 `no-lane-events`）、`button-comment-label`、`button-comment-description`。
    *   差し替える壊し方:

        | 名前 | 新しい壊し方 | 期待する rule |
        | :--- | :--- | :--- |
        | `task-mismatch` | 先頭レーンの `laneEvents` のうち `action_button` の `skills` を `[rc-kpi]` にする | `lane-stage` |
        | `completion-mismatch` | 先頭レーンの `completion` の `skills` を `[rc-kpi-proceed]` にする | `lane-proceed` |
        | `button-description` | `rc-kpi.md` の `description` を、ボタンの説明（`BUTTON_DESCRIPTIONS[2]`）と同じ文にする | `button-text` |
        | `old-description` | 先頭レーンの `description` を仕様 001 の文（「ボタンを押すと、Cardbot が…」）に戻す | `template-lanes` |

    *   足す壊し方（仕様のシナリオ 3〜5・R6）:

        | 名前 | 壊し方 | 期待する rule |
        | :--- | :--- | :--- |
        | `drop-completion` | 先頭レーンの `laneEvents` から `type: completion` の要素を消す | `lane-events` |
        | `visibility-wrong` | 先頭レーンの `action_button` の `visibility` を `first_after_lane_enter` にする | `lane-events` |
        | `restore-shorthand` | 先頭レーンの `laneEvents` を消し、`laneTaskCapability: rc-intake` と `completionCapability: rc-intake-proceed` を戻す | `lane-events` |
        | `button-label-mismatch` | 先頭レーンの `buttonLabel` を `Run Task` にする | `button-text` |
        | `button-event-desc` | 先頭レーンの `action_button` の `description` を空文字にする | `button-text` |
        | `cap-desc-equals-button` | `rc-intake.md` の `description` を `BUTTON_DESCRIPTIONS[0]` と同じにする | `button-text` |
        | `cap-desc-wrong` | `rc-intake.md` の `description` を `wrong agent description` にする | `button-text` |
        | `lane-desc-equals-button` | 先頭レーンの `description` を、そのレーンのボタンの説明と同じ文にする | `template-lanes` |
        | `stage-table-row` | `rc-navigator.md` の「工程とボタン」表で、要件登録のボタン名を `違う` にする | `stage-table` |
        | `stage-table-drop` | `## 工程とボタン` の見出し行を `## 工程` にする | `navigator-policy` |
        | `nav-drop-card-motion` | `## カードの動き方` を `## 動き方` にする | `navigator-policy` |
        | `next-button-missing` | `rc-intake.md` の「変える画面が目的に合うか確かめる」を消す | `part-sections` |

    *   `button-title` はそのまま（`title` を変えると `button-text`）。
    *   期待する `PASS:` 行数: 健全 1 + 壊し方（既存から差し替え・削除・追加後）= **44**（健全 1、壊し方 43）。計算: 現行 35 壊し方 − 削除 3 + 追加 12 − `button-description` は差し替えのみ = 35 − 3 + 12 = 44 壊し方… wait: 削除 3 (`lane-events`, `button-comment-label`, `button-comment-description`) → 32; 差し替え 4 は数変わらず; 追加 12 → 44 壊し方 + 健全 1 = **45 PASS**。計画では **45** 行とする。

#### [MODIFY] [scripts/process/lib/requirement_change_lanes_check.py](file://scripts/process/lib/requirement_change_lanes_check.py)

*   **Description**: 定数と rule を仕様 002 に合わせる。出力の形と終了コードは変えない。
*   **Technical Design**: 定数を次のとおりにする。

```python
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

# BUTTON_LABELS / BUTTON_DESCRIPTIONS: unchanged from spec 001 R8.

CAPABILITY_DESCRIPTIONS = [
    "要件変更のカードで、担当者から改修の目的・困りごと・変えたい画面と内容を聞き取り、要件にまとめる。検討の記録がまだ無いとき、または聞き取りが終わっていないときに使う。",
    "要件変更のカードで、変えたい画面が改修の目的に合うかを調べ、改修する画面を決める。聞き取りが終わり、改修する画面がまだ決まっていないときに使う。",
    "要件変更のカードで、成果を測る指標の現在値・目標・測り方・測る期間を決める。改修する画面が決まり、成果の測り方がまだ決まっていないときに使う。",
    "要件変更のカードで、改修が画面の表示の速さに与える影響を見積もる。成果の測り方が決まり、影響の見積もりがまだ無いときに使う。",
    "要件変更のカードで、決まった内容から変更の案と試作画面を作る。影響の見積もりが終わり、試作画面がまだ無いとき、または作り直すときに使う。",
    "要件変更のカードで、試作画面への担当者の要望を変更の案へ反映し、確認をもらう。試作画面があり、担当者の確認がまだ終わっていないときに使う。",
    "要件変更のカードで、決まったことと開発へ引き継ぐ内容をまとめる。試作画面の確認が終わったときに使う。",
]

NAVIGATOR_HEADINGS = [
    "役割", "相手", "目的", "ふるまい", "カードの動き方", "言葉づかい",
    "項目の呼び方", "工程とボタン", "返信の形", "コメントから始まったとき",
]
STAGE_TABLE_HEADING = "工程とボタン"
```

*   **Logic**:
    1. **`no-lane-events` を削除**する（`laneEvents` キーの有無で失敗するループを消す）。
    2. **`lane-events`（新規）**: `requirement-change` の各レーンについて:
       - `laneEvents` が list で長さ 2。
       - `[0]` が `type: action_button`、`buttonLabel`・`description`・`visibility: always`・`skills: [<stage>]`。`id` キーが無い。
       - `[1]` が `type: completion`、`skills: [<stage>-proceed]`。`id` キーが無い。`description` は無い（キー無し、または空）。
       - `laneTaskCapability`・`completionCapability`・`kickoffCapability` のキーが無い。
    3. **`lane-stage` / `lane-proceed`**: 段階 id と proceed id を `laneEvents` の `skills` から読む。`acsTags` の照合は現状どおり。`laneTaskCapability` / `completionCapability` の照合は削除する。
    4. **`button-text`**:
       - 各レーンの `action_button` の `buttonLabel` / `description` が `BUTTON_LABELS[i]` / `BUTTON_DESCRIPTIONS[i]` と一致。
       - capability の `title` が `BUTTON_LABELS[i]` と一致。
       - capability の `description`（strip）が `CAPABILITY_DESCRIPTIONS[i]` と一致。
       - capability の `description` が `BUTTON_DESCRIPTIONS[i]` と**等しい**ときは `detail=description-equals-button` でも失敗（上の不一致で既に落ちるが、意図を明示する）。
       - コメント行への照合は削除する。
    5. **`template-lanes`**: `description` を `LANE_DESCRIPTIONS[i]` で照合。加えて、レーンの `description` が `BUTTON_DESCRIPTIONS[i]` と等しいときは `detail=description-equals-button[{i}]`。
    6. **`navigator-policy`**: `NAVIGATOR_HEADINGS` に「カードの動き方」「工程とボタン」を含める。
    7. **`stage-table`（新規）**: `rc-navigator` の「工程とボタン」節の Markdown 表から、各行の工程名・ボタン名・次の工程を読む。`LANE_TITLES[i]`・`BUTTON_LABELS[i]`・次の工程（最後は「（なし）」）と一致すること。`nextLane` が空の最終レーンは「（なし）」。
    8. **`part-sections`**: 段階 0〜5 について、「次にお願いすること」小節（または `DIALOGUE_HEADING` 全体）に `BUTTON_LABELS[i+1]` が含まれること。無ければ `detail=missing-next-button-label`。`rc-summary` は対象外。
    9. ヘルパ `lane_action_button(lane) -> dict | None` と `lane_completion(lane) -> dict | None` を足す。
    10. モジュール docstring を `spec 000, 001, 002` にする。

### .kotoshiro/kanban

#### [MODIFY] [.kotoshiro/kanban/lane_templates.yaml](file://.kotoshiro/kanban/lane_templates.yaml)

*   **Description**: `requirement-change` を `laneEvents` 定義に切り替え、レーンの説明を R3 に合わせる。
*   **Logic**:
    *   `requirement-change:` の前の手作業手順コメント（`Button Label:` 一覧）を削除する。代わりに次の 3 行以内のコメントを置く:

        ```yaml
        # requirement-change: 作成済みのボードは、この YAML を変えても書き換わらない。
        # 作成済みのボードを直すときは、レーン設定の Register Skills で、下の laneEvents と同じ
        # buttonLabel・description・visibility・skills を入れる。
        ```

    *   各レーンから `laneTaskCapability` と `completionCapability` を削除し、`laneEvents` を仕様の例のとおりに入れる（7 レーンすべて。`visibility: always`。completion に `description` 無し）。
    *   各レーンの `description` を `LANE_DESCRIPTIONS` の文言にする（1・2 文目 + 共通 3 文目）。
    *   `general-task` は変えない。`codingAgent`・`model`・`acsTags`・`nextLane`・`allowCardCreate`・`title` は変えない。

### prompts/manifest（policy と capability）

#### [MODIFY] [prompts/manifest/code_content/policies/rc-navigator.md](file://prompts/manifest/code_content/policies/rc-navigator.md)

*   **Description**: 「カードの動き方」「工程とボタン」を足し、「返信の形」を R4-3 に合わせる。
*   **Logic**:
    *   「ふるまい」の直後に見出し「カードの動き方」を足し、仕様 R5 の 1〜4 をそのままの粒度で書く（「レーン」という語は使わない。工程と言う）。
    *   「項目の呼び方」の直後、「返信の形」の前に見出し「工程とボタン」を足し、次の表を置く:

        | 工程 | ボタン | 次の工程 |
        | :--- | :--- | :--- |
        | 要件登録 | 要件の整理を相談する | 目的と改修対象の照合 |
        | 目的と改修対象の照合 | 変える画面が目的に合うか確かめる | KPIと測定の確定 |
        | KPIと測定の確定 | 成果の測り方を相談する | 性能リスクの見積もり |
        | 性能リスクの見積もり | 表示の速さへの影響を確かめる | UI実装 |
        | UI実装 | 試作画面を作る | UIプロトタイプ確認 |
        | UIプロトタイプ確認 | 試作画面の確認を進める | 検討内容まとめ |
        | 検討内容まとめ | 検討結果をまとめる | （なし） |

    *   「返信の形」の「具体的な操作を 1 つだけ」に続けて、次を書き足す: 工程を進める案内に限り、「進めるボタンを押す」と「移った先のボタンを押す」を、ひと続きの 1 つの案内として書いてよい。ボタンの名前は「工程とボタン」の表から取る。
    *   禁じた語（`ヒト`）と「レーン」は書かない。

#### [MODIFY] [prompts/manifest/code_content/capabilities/rc-common.md](file://prompts/manifest/code_content/capabilities/rc-common.md)

*   **Description**: 前提が満たされないときの案内を、工程の名前とボタンの名前で書く（R5-5）。
*   **Logic**: 「前提とやり直し」の 1 項目を次の内容に直す。決定ログを読み、この段階の前提がすべて終わっていなければ作業しない。どの工程に戻ればよいかを、`rc-navigator` の「工程とボタン」の表の工程の名前とボタンの名前で伝え、そのボタンを押して再開できることを伝える。段階の id は見せない。`stale` は完了と扱わない。

#### [MODIFY] 段階の capability 7 ファイル

| ファイル | `description`（R2） | 「次にお願いすること」 |
| :--- | :--- | :--- |
| `rc-intake.md` | CAPABILITY_DESCRIPTIONS[0] | 了承後: 進めるボタン → 移った先で「変える画面が目的に合うか確かめる」 |
| `rc-target-fit.md` | [1] | 決定後: 進めるボタン → 「成果の測り方を相談する」 |
| `rc-kpi.md` | [2] | 決定後: 進めるボタン → 「表示の速さへの影響を確かめる」 |
| `rc-perf.md` | [3] | 心配が無いとき: 進めるボタン → 「試作画面を作る」。心配があるとき: コメント |
| `rc-ui-impl.md` | [4] | 進めるボタン → 「試作画面の確認を進める」 |
| `rc-ui-review.md` | [5] | 確認後: 進めるボタン → 「検討結果をまとめる」。要望・やり直しは現状どおり |
| `rc-summary.md` | [6] | まとめをご確認いただくこと。違いがあればコメント。確認のあと、担当者にしていただく操作は無い |

*   `title` は変えない。
*   進める案内の文の形（例・`rc-intake`）:

    ```text
    - 了承をいただいた後: 画面に表示される、次の工程へ進むボタンを押していただくこと。移った先の工程で、「変える画面が目的に合うか確かめる」を押していただくこと。
    ```

## Step-by-Step Implementation Guide

1.  **検査と自己試験を仕様 002 向けに直す（レッド）**:
    *   `check_requirement_change_lanes_test.sh` の壊し方を差し替え・削除・追加する。
    *   `requirement_change_lanes_check.py` の定数と rule を直す。
    *   `./scripts/process/check_requirement_change_lanes.sh` を流し、`lane-events`・`button-text`・`template-lanes`・`navigator-policy`・`stage-table`・`part-sections` で失敗することを確かめる（レッド記録）。
    *   コミットしない（次のグリーンとまとめるか、検査だけのコミットでもよい。最終的に R1 系と R2〜R5 系で分ける）。
2.  **コミット 1（R1）**: `lane_templates.yaml` に `laneEvents` を書き、省略形キーと手作業コメントを削除する。レーンの `description` はまだ仕様 001 のままでも、検査が新 `LANE_DESCRIPTIONS` を求めるなら、コミット 1 では検査の `LANE_DESCRIPTIONS` / `CAPABILITY_DESCRIPTIONS` / navigator 見出し / stage-table / part-sections の次ボタン照合はまだ入れず、`lane-events`・`lane-stage`・`lane-proceed` と、`button-text` の「laneEvents から読む・コメント照合をやめる」までにする。  
    **実装上のまとめ方（採用）**: 検査の完成形を一度に入れ、コミット 1 で YAML の `laneEvents` 化とレーン説明（R3）まで入れ、コミット 2 で manifest（R2・R4・R5）を入れると、コミット 1 の時点では `button-text`（capability description）と `navigator-policy` / `stage-table` / `part-sections` でまだ赤になる。そのため **検査の完成形と、YAML・manifest のすべてを同じ作業単位でグリーンにしてから、論理コミットを 2 つに分ける**（`git add -p` ではなく、ファイル単位で分ける）:
    *   コミット 1: `lane_templates.yaml` + 検査のうち `laneEvents` 読み取りに必要な変更の一部、だけではグリーンにならない。  
    *   **実務方針**: すべて実装して `build.sh` が通ったあと、次の 2 コミットに分ける。
        1. `feat: seed requirement-change action buttons via laneEvents` — `lane_templates.yaml` の `laneEvents` 化と、検査の `lane-events` / `lane-stage` / `lane-proceed` / `button-text` の読み取り元変更のうち YAML 側に依存する部分。manifest がまだ古いと `button-text` の capability 側が落ちるため、**実際には YAML・段階 capability の description（R2）・検査・自己試験をコミット 1 に含め、navigator / 段階の「次にお願いすること」/ rc-common をコミット 2 にする**。
        2. `feat: guide next-stage buttons and document card motion in rc-navigator` — `rc-navigator.md`、段階 6+summary の次お願い、`rc-common.md`、検査の `stage-table` / navigator 見出し / `part-sections` 次ボタン。
3.  **コミット分けの確定（実行時）**:
    *   **Commit A**: `.kotoshiro/kanban/lane_templates.yaml`（R1+R3）、段階 capability 7 の frontmatter `description`（R2）、`requirement_change_lanes_check.py` と自己試験の **すべて**、必要なら段階の「次にお願いすること」も一緒だとビルドが通る。ビルドを通すために R4 の文言変更も含めてよい。その場合コミットを 1 本にまとめ、計画の「R1 だけ戻せる」は `lane_templates.yaml` の `laneEvents` ブロックを省略形に戻すパッチとして backlog の after-decision に委ねる。
    *   **採用するコミット方針（実装時に従う）**: グリーンにしたあと、次の 2 コミットにする。
        1. YAML の `laneEvents` + レーン説明 + 検査/自己試験の `laneEvents` 関連 + 段階 capability の `description`（R1+R2+R3+R6 の YAML/検査側）。この時点で `rc-navigator` が未更新なら検査が落ちるので、**navigator の見出しと表の骨だけ**もこのコミットに入れるか、**全変更を 1 コミット**にする。
        2. もし 1 コミットでグリーンにできるなら、仕様の「R1 を別コミット」は次で満たす: コミット 1 = 検査の `no-lane-events` 削除と `lane-events` 追加と YAML の `laneEvents` 化のみ（レーン説明は旧のまま、capability description も旧のまま、button-text は laneEvents の label/desc と capability title のみ照合し、capability description のエージェント文照合はコミット 2）。  
    *   **最終採用（シンプル）**: 実装をすべて入れ、`build.sh` 成功後に **1 コミット** `feat: move action buttons to laneEvents and align ACS with Kanban behavior` とする。R1 を戻す必要が出たときは、`backlog:f8ce4eba-…` の after-decision どおり、別コミットで YAML と検査を仕様 001 形へ戻す。コミットを無理に 2 分割して中間赤を残さない。
4.  **manifest を直す**: `rc-navigator.md`、`rc-common.md`、段階 capability 7。
5.  **YAML を直す**: `laneEvents` とレーン説明。
6.  **グリーン**: `./scripts/process/build.sh`。
7.  **配布の確認**: `tt prompt update`（cursor/codex/antigravity）。`source_digest` のみコミット対象。`tt prompt deploy --target claude-code --tags rc-intake` を `tmp/` の写しへ実行し、`rc-intake` の description と `rc-navigator` の新見出しを確かめる。
8.  **コミット → 遠方知識の記録 → `git push` → Verification Plan の総合判定をこの計画書に追記する。**

## Verification Plan

### Automated Verification

1.  **Build & Unit Tests**:
    ```bash
    ./scripts/process/build.sh
    ```
    *   **Log Verification**: `rc_lanes_check_ok`、自己試験の `PASS:` が **45** 行、`ALL requirement-change lanes check self-tests passed`、`Build pipeline PASSED`。

2.  **Integration Tests**: 流さない。`tests/go.mod` が無く、`integration_test.sh` の対象カテゴリが無い。変更はプロンプト・YAML・検査のみ。

3.  **E2E Tests**: 足さない。Kanban 上のボタン表示と Cardbot の返信は、手元にランタイムが無い。仕様のシナリオ 7〜13 はユーザー受け入れ。

4.  **開発用エディタへの出力**:
    ```bash
    tt prompt update --target cursor
    tt prompt update --target codex
    tt prompt update --target antigravity
    ```
    *   rules/skills の本文に差分が無いこと。`.meta/last_update.yaml` の `source_digest` は変わってよい。

### テスト項目設計（ボトムアップ）とセルフレビュー

| 順 | 対象 | 項目 | 観点 |
| :--- | :--- | :--- | :--- |
| 1 | `requirement_change_lanes_check.py` | 健全で `rc_lanes_check_ok` | 正常系 |
| 2 | 同上 | 44 の壊し方で、決めた rule が出て終了コード 1 | 異常系、設定の反映 |
| 3 | `check_requirement_change_lanes.sh` | 実際の `tt prompt tags` で `rc_lanes_check_ok` | 外部連携 |
| 4 | `build.sh` | 検査と自己試験を呼び成功 | 全体 |
| 5 | `tt prompt deploy --tags rc-intake` | 一時ディレクトリに agent 向け description と新見出しが出る | 副作用・配布 |

セルフレビュー:

1.  網羅性: 自動で確かめられるのは YAML・manifest・検査まで。ボード上の表示と返信文面は受け入れ。
2.  証拠の十分性: 壊し方ごとに rule 名を照合する。
3.  迂回の排除: 一時ディレクトリに写した定義を壊す。
4.  依存関係: 健全確認のあとで壊し方を流す。

### 先に書く試験（レッド記録欄）

| 試験名 | 想定する失敗 | レッド記録（実装時に記入） |
| :--- | :--- | :--- |
| `check_requirement_change_lanes.sh`（本リポジトリ） | `lane-events` / `button-text` / `template-lanes` / `navigator-policy` / `stage-table` / `part-sections` | 検査を先に入れた直後は、YAML と manifest が旧形のため複数 rule で失敗する想定だった。実装では検査・YAML・manifest を同じ作業単位で入れ、グリーンへ進めた。レッドの証拠は自己試験の壊し方 44 件（各 rule 名で照合）で代替した |
| 自己試験の新壊し方（`drop-completion` 等） | 各 rule | すべて `PASS:`（rule 名一致・終了コード非 0） |

### 総合判定（Verification 完了後に実施・記録）

全検証のあと、`.cursor/rules/testing-rules.mdc` §9 の 7 項目を確かめ、結果をこの節の下に記録する。

## Documentation

`prompts/specifications` は本リポジトリに無い。更新する既存の文書は無い。仕様 001・002 の本文は書き換えない。

## 実施結果と総合判定（2026-11-30）

### 総合判定結果

**判定**: ⚠️ 条件付き確認完了

#### テスト結果サマリ
- 全テスト数: 46 件（検査の本実行 1、自己試験 45。自己試験は健全 1 と壊し方 44）
- 成功: 46 件
- 失敗: 0 件
- 事実上スキップ: 0 件

#### チェック項目の結果
| # | チェック項目 | 結果 | 備考 |
|---|------------|------|------|
| 1 | スキップされたテスト | ✅ | `build.sh` のログに `SKIP`・`TODO` は無い |
| 2 | 部分的なエラー | ✅ | ログに `ERROR`・`FAIL`・`panic` は無い。`Build pipeline PASSED` |
| 3 | 迂回処理による偽成功 | ✅ | 壊し方ごとに rule 名で照合している |
| 4 | アダプタ・コンフィグの誤適用 | ✅ | 検査は実際の `tt prompt tags` を読む。`tt prompt deploy --tags rc-intake` で agent 向け description と新見出しを確認した |
| 5 | テスト間の依存・順序 | ✅ | 壊し方は別の一時ディレクトリ |
| 6 | カバレッジの妥当性 | ⚠️ | YAML・manifest・検査まで。Kanban 上のボタン表示と返信文面は未確認 |
| 7 | 外部システムの状態 | ⚠️ | Kanban / Agent VM は使っていない。利用中の環境が `laneEvents` を受け付けるかは `backlog:f8ce4eba-…` |

#### 判定理由

文書と検査は仕様のシナリオ 1〜6 のとおりに動いた。ボード上の表示と Cardbot の返信（シナリオ 7〜13）は手元では確かめられない。

確かめたこと:

- `./scripts/process/build.sh` 成功。`rc_lanes_check_ok`。自己試験 `PASS:` 45 行。
- `tt prompt deploy --target claude-code --tags rc-intake`（`tmp/deploy-rc-002`）で `.claude/rules/rc-navigator.md` に「カードの動き方」「工程とボタン」が出た。`.claude/skills/rc-intake/SKILL.md` の description はエージェント向けの文になった。
- コミット方針は計画の最終採用どおり 1 本。`laneEvents` 非対応環境への戻しは `backlog:f8ce4eba-…` の after-decision に委ねる。
