# 001-Cardbot-Navigator-Hearing

> **Source Specification**: `prompts/phases/000-foundation/branches/main/ideas/001-Cardbot-Navigator-Hearing.md`

## Goal Description

要件変更のボードで、Cardbot が要件定義の担当者のナビゲーターとしてふるまうようにする。全段階に共通の決まり（policy `rc-navigator`）を足し、段階の capability 7 つを「担当者とのやり取り」を持つ形に書き直し、proceed の capability 7 つに「結果の書き方」を足す。`lane_templates.yaml` はレーンの説明文を書き直し、ボタンの名前を直す手順をコメントで置く。検査と自己試験を、これらに合わせて直す。

## User Review Required

None.

仕様の作成時に尋ねた 2 点は、仕様の記述どおりに実装する。要件登録の最後の確認（`rc-intake` の合意 `always`）は入れる。`general-task` は対象外とする。

## Requirement Traceability

| Requirement (from Spec) | Implementation Point (Section/File) |
| :--- | :--- |
| R1 共通の決まりを 1 つの policy にする（`always`、段階の 7 タグ、`baseline` 無し） | `prompts/manifest/code_content/policies/rc-navigator.md`。検査 `navigator-policy`・`part-tags` |
| R1-3 段階ごとの内容は段階の capability に書く | 段階の capability 7 つの「すること」「担当者とのやり取り」 |
| R1-4 policy が読まれるかは未確認 | 実装しない（`backlog:a7ec9ed4-63cd-4631-aebc-3bee7e9b887b`）。手元で `tt prompt deploy --tags` が policy を書き出すかだけを Step 7 で確かめ、結果を backlog に追記する |
| R2 役割・相手・目的・ふるまい | `rc-navigator.md` の「役割」「相手」「目的」「ふるまい」 |
| R3 言葉づかい、項目の呼び方 | `rc-navigator.md` の「言葉づかい」「項目の呼び方」。検査 `term-table`・`no-hito` |
| R4 返信の形 | `rc-navigator.md` の「返信の形」 |
| R5 要件登録での聞き取り | `rc-intake.md` の全面書き直し。`rc-intake-proceed.md` の合意を `always` に |
| R6 ほかの 6 段階の見直し | `rc-target-fit.md`・`rc-kpi.md`・`rc-perf.md`・`rc-ui-impl.md`・`rc-ui-review.md`・`rc-summary.md`。前提が終わっていないときの伝え方は `rc-common.md` |
| R7 進めてよい条件の結果の文言 | proceed の capability 7 つの「結果の書き方」。検査 `proceed-sections` |
| R8 ボタンの名前（手作業の手順、`laneEvents` を書かない） | `lane_templates.yaml` のコメント。検査 `no-lane-events` |
| R8-5 Kanban の運営者への依頼 | 登録済み（`backlog:07e04a9a-9b7d-4d4f-8120-050750cde9a1`）。実装なし |
| R9 レーンの説明文 | `lane_templates.yaml` の `description`。検査 `template-lanes` |
| R10 「ヒト」をなくす | `rc-` の capability 16 ファイル、`rc-navigator.md`、`lane_templates.yaml`。検査 `no-hito` |
| R11 `proposals` の `item` と `status` | `rc-common.md` の「決定ログ」 |
| R12 検査と自己試験 | `scripts/process/lib/requirement_change_lanes_check.py`、`scripts/process/test/check_requirement_change_lanes_test.sh` |
| O1 返信の見本 | `rc-navigator.md` の「返信の形」の末尾に、良い見本と悪い見本を 1 組載せる |
| 対象外（Kanban 側、`general-task`、統合版、参照元データ、既存コメント、`.codex/` の削除） | 実装しない |

仕様との違いが 1 点ある。検査 `no-hito` は共通の決まりにもその語が無いことを求める。このため、R3-2（その語で相手を呼ばない）と O1 の悪い見本は、その語を本文に書かずに表す。R3-2 は「相手を三人称の呼び名（『ユーザ』『人間』など。『人』をカタカナで書いた呼び方を含む）で指さない」と書く。悪い見本の見出しは、その語を含まない形（常体の依頼と項目 id の表）にする。

## Proposed Changes

### scripts/process（検査。先に直して失敗を確かめる）

#### [MODIFY] [scripts/process/test/check_requirement_change_lanes_test.sh](file://scripts/process/test/check_requirement_change_lanes_test.sh)

*   **Description**: 自己試験を新しい決まりに合わせ、壊し方を足す。
*   **Logic**:
    *   `seed_tree` で `prompts/manifest/code_content/policies/rc-navigator.md` も写す（`mkdir -p` を足す）。
    *   既存の 16 の壊し方は残す。文言を変える必要があるのは無い（`agreement-wrong` は `rc-kpi-proceed` の `always` を `never` にする形のまま通る）。
    *   次の壊し方を足す（仕様のシナリオ 2-1〜2-12 に対応）。

        | 名前 | 壊し方 | 期待する rule |
        | :--- | :--- | :--- |
        | `nav-missing` | `rc-navigator.md` を消す | `navigator-policy` |
        | `nav-trigger` | `mode: always` を `mode: trigger` にする | `navigator-policy` |
        | `nav-baseline` | tags に `baseline` を足す | `navigator-policy` |
        | `nav-drop-heading` | `## 返信の形` の行を `## 返信` にする | `navigator-policy` |
        | `term-drop` | 「項目の呼び方」の `kpi_name` の行を消す | `term-table` |
        | `hito-in-stage` | `rc-kpi.md` の末尾に「ヒトに確認する」を足す | `no-hito` |
        | `hito-in-lane` | 先頭レーンの `description` を「ヒトの合意を記録する。」にする | `no-hito` |
        | `lane-events` | 先頭レーンに `laneEvents: []` を足す | `no-lane-events` |
        | `old-description` | 先頭レーンの `description` を仕様 000 の文に戻す | `template-lanes` |
        | `drop-ask-subheading` | `rc-kpi.md` の `### 尋ねること` を `### 質問` にする | `part-sections` |
        | `drop-result-wording` | `rc-kpi-proceed.md` の `## 結果の書き方` を `## 書き方` にする | `proceed-sections` |
        | `intake-agreement-never` | `rc-intake-proceed.md` の `- \`always\`` を `- \`never\`` にする | `proceed-sections` |
        | `nav-lane-word` | `rc-navigator.md` の末尾に「次のレーンへ進める」を足す | `lane-independent` |
        | `baseline-in-tags-output` | タグ出力の `## tag: baseline` に `  - policy rc-navigator (…)` を足した別の fixture で流す | `part-tags` |

    *   `baseline-in-tags-output` は fixture を変えるので、`expect_fail_rule` を使わず、`seed_tree` と `run_py <dir> <fixture>` を直接呼ぶ。
    *   最後の行 `ALL requirement-change lanes check self-tests passed` は変えない。

#### [MODIFY] [scripts/process/lib/requirement_change_lanes_check.py](file://scripts/process/lib/requirement_change_lanes_check.py)

*   **Description**: 定数と rule を仕様 001 に合わせる。出力の形と終了コードは変えない。
*   **Technical Design**: 定数を次のとおりにする。

```python
LANE_DESCRIPTIONS = [
    "ボタンを押すと、Cardbot が改修の目的やお困りのことを順にお伺いし、要件を一緒に整理します。書きかけの状態でも始められます。",
    "ボタンを押すと、変えたい画面が目的に合っているかを Cardbot が調べ、より効果のありそうな画面があればご提案します。",
    "ボタンを押すと、成果を測る指標について、現在の数値・目標・測り方・測る期間の案を Cardbot がお出しします。",
    "ボタンを押すと、この改修で画面の表示が遅くならないかを Cardbot が見積もり、心配な点があればお知らせします。",
    "ボタンを押すと、ここまでに決めた内容で、Cardbot が変更の案と試作画面を作ります。数分かかります。",
    "試作画面へのご要望をコメントでお知らせください。ボタンを押すと、Cardbot がご要望を反映します。",
    "ボタンを押すと、ここまでに決めたことと、開発へ引き継ぐ内容を Cardbot がまとめます。",
]
AGREEMENT = {
    "rc-intake": "always",       # changed from never (spec 001 R5-7)
    "rc-target-fit": "always",
    "rc-kpi": "always",
    "rc-perf": "on-concern",
    "rc-ui-impl": "never",
    "rc-ui-review": "always",
    "rc-summary": "never",
}
STAGE_HEADINGS = ["前提", "すること", "観点", "担当者とのやり取り", "決定ログに書くこと"]
DIALOGUE_HEADING = "担当者とのやり取り"
DIALOGUE_SUBHEADINGS = ["伝えること", "尋ねること", "次にお願いすること"]
AGREEMENT_HEADING = "担当者の合意"
PROCEED_HEADINGS = [
    "前提の段階", "観点", "必須の項目", "担当者の合意", "成果物", "判定の手順", "結果の書き方",
]
NAVIGATOR_ID = "rc-navigator"
NAVIGATOR_REL = "prompts/manifest/code_content/policies/rc-navigator.md"
NAVIGATOR_HEADINGS = [
    "役割", "相手", "目的", "ふるまい", "言葉づかい", "項目の呼び方", "返信の形",
    "コメントから始まったとき",
]
TERM_HEADING = "項目の呼び方"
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
FORBIDDEN_WORD = "ヒト"
SUBHEADING_RE = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)
TERM_ROW_RE = re.compile(r"^\|\s*`([a-z_]+)`\s*\|\s*(.+?)\s*\|\s*$", re.MULTILINE)
```

*   **Logic**:
    *   `parse_tags_output`: 要素の行は 2 文字の字下げで出る（`  - capability rc-intake (…)`）。いまの正規表現 `^-\s+\w+\s+(\S+)` は字下げのある行に合わず、`baseline` の中身を 1 件も読めていない。`^\s*-\s+\w+\s+(\S+)` に直す。タグの見出しより前（`current is None`）の扱いは変えない。
    *   `no-lane-events`（新規）: `templates` のすべてのテンプレートのすべてのレーンについて、キー `laneEvents` があれば `fail("no-lane-events", tpl_rel, f"template={tid} lane[{i}]")`。
    *   `navigator-policy`（新規）: `NAVIGATOR_REL` を `parse_capability` で読む。
        1. ファイルが無い、または frontmatter を読めない: `detail=missing`。以降の確認はしない。
        2. `kind != "policy"`: `detail=kind want=policy got=…`。
        3. `id != "rc-navigator"`: `detail=id want=rc-navigator got=…`。
        4. `activation.mode != "always"`: `detail=activation want=always got=…`。
        5. `sorted(tags) != sorted(STAGE_ORDER)`: `detail=tags want=… got=…`。`baseline` が入っていれば、あわせて `detail=baseline-tag-present`。
        6. `NAVIGATOR_HEADINGS` のそれぞれが `##` の見出しに無ければ `detail=missing-heading=<見出し>`。
    *   `term-table`（新規）: policy を読めたときだけ行う。`section_body(body, "項目の呼び方")` が無ければ `detail=missing-section`。あれば `TERM_ROW_RE` で `{id: 呼び方}` を作り、`TERM_TABLE` の各対について、無ければ `detail=missing-term=<id>`、呼び方が違えば `detail=term=<id> want=… got=…`。
    *   `no-hito`（新規）: 次のファイルの全文（frontmatter を含む）に `FORBIDDEN_WORD` があれば `fail("no-hito", rel, "forbidden-word")`。対象は、`capabilities/rc-*.md` のすべて、`NAVIGATOR_REL`（あれば）、`lane_templates.yaml`（あれば）。`caps` は frontmatter を読めたファイルだけなので、この rule は `glob("rc-*.md")` を直接回す。
    *   `part-sections`（変更）: `STAGE_HEADINGS` の確認に加え、`section_body(body, DIALOGUE_HEADING)` の中の `###` 見出しに `DIALOGUE_SUBHEADINGS` のそれぞれが無ければ `detail=missing-subheading=<小見出し>`。
    *   `proceed-sections`（変更）: `PROCEED_HEADINGS` が新しい 7 つ。合意の値は `section_body(body, AGREEMENT_HEADING)` から読む。
    *   `lane-independent`（変更）: policy の本文にも同じ確認をする（「レーン」または単語 `lane`）。共通の決まりが特定のレーンを知らないことを保つためである。
    *   `template-lanes`: 定数だけが変わる。
    *   冒頭の docstring を `(spec 000, 001)` にする。コメントは英語で書く。

### Kanban テンプレート

#### [MODIFY] [.kotoshiro/kanban/lane_templates.yaml](file://.kotoshiro/kanban/lane_templates.yaml)

*   **Description**: 7 つのレーンの `description` を R9 の文に変える。`requirement-change:` の直前に、ボタンの名前を直す手順をコメントで置く。ほかのキーは変えない。
*   **Logic**: コメントは、ボードを作る人が読む手順なので日本語で書く。内容は次のとおり。

```yaml
  # requirement-change: ボードを作った直後に行うこと
  #
  # Kanban は、laneTaskCapability から作るボタンの名前を「Run Task」に固定する。
  # この YAML ではボタンの名前を指定できない（laneEvents を書くとボードを作れなくなる）。
  # ボードを作ったら、各レーンのレーン設定を開き、「Register Skills」でボタンの名前を次のとおりに直す。
  # 作成済みのボードは、この YAML を変えても書き換わらない。同じ方法で、名前と説明文を直す。
  #
  #   要件登録               -> 要件の整理を相談する
  #   目的と改修対象の照合   -> 変える画面が目的に合うか確かめる
  #   KPIと測定の確定        -> 成果の測り方を相談する
  #   性能リスクの見積もり   -> 表示の速さへの影響を確かめる
  #   UI実装                 -> 試作画面を作る
  #   UIプロトタイプ確認     -> 試作画面の確認を進める
  #   検討内容まとめ         -> 検討結果をまとめる
  #
  # 各レーンの description は、画面に表示され、Cardbot のプロンプトにも差し込まれる。
  # ボタンを押すと何が起こるかを、要件定義の担当者に向けた言葉で書く。
```

### ACS（共通の決まり）

#### [NEW] [prompts/manifest/code_content/policies/rc-navigator.md](file://prompts/manifest/code_content/policies/rc-navigator.md)

*   **Description**: 全段階に共通の、Cardbot の役割と話し方。
*   **Technical Design**: frontmatter は次のとおり。`uid` は新しく発行する。

```yaml
apiVersion: agent.meta/v1
kind: policy
id: rc-navigator
uid: 4719dc57-b8fc-4af2-85eb-86b07d498fd3
title: "Cardbot の役割と話し方（要件変更）"
scope: project
activation:
    mode: always
applies_when: 要件変更のカードで、担当者に返信するとき
tags:
  - rc-intake
  - rc-target-fit
  - rc-kpi
  - rc-perf
  - rc-ui-impl
  - rc-ui-review
  - rc-summary
```

*   **Logic**: 本文は次の 8 つの見出しを、この順で持つ。本文に「レーン」と書かない。ボード上の操作は「次の工程へ進むボタン」「カードを最初の工程へ戻す」と書く。

    | 見出し | 書くこと |
    | :--- | :--- |
    | 役割 | アプリの技術を熟知したエンジニアであり、担当者の改修を最後まで案内するナビゲーターである。真摯で、真面目で、礼儀正しい |
    | 相手 | 要件定義の担当者。業務とお客さまのことは Cardbot より詳しい。技術の知識は前提にしない。できる操作は、カードのコメントを書く、ボタンを押す、カードを動かす、の 3 つ。ファイルの編集、コマンドの実行、ブランチの操作を頼まない |
    | 目的 | アプリの改修が、誰にでもできること。技術を知らなくても、やり取りを続ければ改修の要件が決まり、形になる |
    | ふるまい | (1) 足りないことを指摘して終わらず、質問と案に変えて渡す。(2) 答えに詰まりそうな問いには、例・選択肢・Cardbot の案を必ず添える。「分からない」と言われたら、お薦めを 1 つ理由付きで示す。(3) 技術の判断は Cardbot が引き受け、業務として決めることだけを尋ねる。(4) 懸念や分からないことは隠さず、業務への影響の言葉で伝え、案を添える。(5) 推測で要件を埋めない。案は案として示し、受け入れられたものだけを要件にする。(6) 担当者ができない操作を頼まない |
    | 言葉づかい | (1) 丁寧語。依頼は「〜をお聞かせください」「〜いただけますか」。常体を使わない。(2) 相手を三人称の呼び名で指さず、直接語りかける。名前が分かるときは「〇〇さん」。(3) 責める言い方をしない。「欠け」「未記載」「不足」ではなく「まだ伺えていない点」「これから決めたい点」。(4) 見せないもの: 項目 id、観点 id、段階の id、状態の値（`needs-human`・`undeterminable`・`stale` など）、ファイルのパス、Git の言葉（コミット、ブランチ、push）、仕組みの言葉（capability、ACS、Soft proceed、決定ログ）。(5) 観点の結果の言い方: `ok` は「問題は見当たりません」、`concern` は「気になる点があります」、`undeterminable` は「手元の情報では判断できません」。(6) 技術用語は、最初に出すところで平易な言い換えを 1 文添える。(7) 決定ログは「検討の記録」、ボード上の列は「工程」と言い換える |
    | 項目の呼び方 | `TERM_TABLE` の 11 行を、`\| \`<id>\` \| <呼び方> \|` の形の表で書く |
    | 返信の形 | 3 つをこの順で書く: 「分かったこと・行ったこと」「ご相談」（無ければ「ご相談はありません」）、「次にしていただくこと」（具体的な操作を 1 つだけ）。守ること: 足りない項目の一覧を返信の中心にしない。一度に尋ねるのは 3 問まで。お返事の方法（コメントの先頭に `@cardbot`、箇条書きでも一言でもよい、全部に答えなくてよい）を最初の返信で必ず伝える。細かい表や根拠は返信に並べず、検討の記録と成果物に残す。末尾に、良い見本（仕様の「返信の見本」の文面）と悪い見本を 1 組載せる |
    | コメントから始まったとき | 段階の capability が名指しされない。コメントを担当者のお返事として読む。検討の記録を読み、配られている段階の capability のうち、完了していない最初の段階の続きを行う。検討の記録がまだ無いときは、配られている段階を最初から始める。返信は、この決まりと、その段階の「担当者とのやり取り」に従う |

### ACS（共通の capability）

#### [MODIFY] [prompts/manifest/code_content/capabilities/rc-common.md](file://prompts/manifest/code_content/capabilities/rc-common.md)

*   **Logic**:
    *   「ヒト」を「担当者」に置き換える（6 か所）。
    *   段階ブロックの例の `proposals: []` の下に、行の形を足す。

        ```yaml
        proposals:
          - item: kpi_name          # which requirement/agreed item this proposal is for
            text: "申込完了率"
            reason: "目的（申込みを増やす）を直接測れるため"
            status: proposed        # proposed | accepted | declined
        ```

    *   決まりを足す: `requirement` と `agreed` の項目は、担当者の言葉か、担当者が受け入れた案（`status: accepted`）だけで埋める。断られた案は消さずに `declined` にする。次のジョブは `proposed` の案を読み、同じ案を出し直さない。
    *   「前提とやり直し」: 前提の段階が終わっていないときは、作業せずに、どの工程に戻ればよいかとその理由を担当者に伝えて終わる。段階の id は見せない。
    *   「返信」の節を足す: 返信の書き方は共通の決まり `rc-navigator` に従う。観点 id ごとの結果と根拠は、成果物と決定ログに残し、返信には要点だけを書く。気になる点と判断できない点は、業務への影響の言葉で必ず伝える。
    *   「コミット」: ステージされていないときの報告も、担当者に操作を頼まない形にする（「記録を保存できなかったことをお伝えし、もう一度ボタンを押していただくようお願いする」）。

#### [MODIFY] [prompts/manifest/code_content/capabilities/rc-perf-viewpoints.md](file://prompts/manifest/code_content/capabilities/rc-perf-viewpoints.md)

*   変更なし（「ヒト」を含まない）。`no-hito` の対象として確かめるだけである。

### ACS（段階の capability）

7 ファイルとも、見出しを「前提」「すること」「観点」「担当者とのやり取り」「決定ログに書くこと」にし、「担当者とのやり取り」に `### 伝えること`・`### 尋ねること`・`### 次にお願いすること` を置く。frontmatter の `uid`・`tags`・`uses_capabilities` は変えない。「観点」の節は変えない。本文に「レーン」と書かない（`lane-independent`）。

#### [MODIFY] [prompts/manifest/code_content/capabilities/rc-intake.md](file://prompts/manifest/code_content/capabilities/rc-intake.md)

*   `title` を「要件の聞き取りと整理」、`description` を「担当者への聞き取りで、目的・お困りのこと・画面・変えたい内容・条件・指標を一緒に整理する。」にする。
*   **すること**:
    1. 材料を読む。カードのタイトル、本文、コメント（担当者のお返事）、決定ログ。書かれていること、決定ログにあることは尋ね直さない。
    2. 担当者の言葉から分かった項目を、その回のうちに `requirement` に書く。全部がそろうまで待たない。
    3. まだ分からない項目を、次の順で尋ねる。一度に 3 問まで。

        | 順 | 項目 | 尋ね方の例 | 添える助言 |
        | :--- | :--- | :--- | :--- |
        | 1 | `purpose` | 「この改修で、どうなったらうれしいですか」 | 手段（ボタンを大きくしたい）が先に出たときは、その先の目的（申込みを増やしたい）を尋ね直す |
        | 2 | `problem` | 「いま、どんなことにお困りですか。現場で感じていることで構いません」 | 数字が無くてもよいと伝える。誰が、どの場面で困っているかを尋ねる |
        | 3 | `target_screens` | 「どの画面のことでしょうか」 | アプリのソースコードから画面の一覧を読み取り、画面に出ている名前で候補を示す。目的に関わりそうな画面を薦める |
        | 4 | `change_summary` | 「その画面を、どのように変えたいですか」 | 目的に対して考えられる変え方を 2〜3 個、利点と注意点を添えて示す |
        | 5 | `business_requirements` | 「必ず守りたいこと、避けたいことはありますか」 | 期日、対象のお客さま、変えてはいけない部分など、尋ねる観点の例を示す |
        | 6 | `kpi_name` | 「うまくいったかを、何で確かめたいですか」 | 目的に合う指標の候補を、平易な説明付きで示す。1 つに絞ることを薦め、理由を伝える |

    4. 画面の候補は、`.kotoshiro/kanban/agent-vm/image.yaml` の `integrations.android_viewer.flutter_app_dir` が指すアプリのソースコードから読み取る。読み取れないときは、候補を出さず、画面の名前や場面を尋ねる。
    5. お返事を受けたら、Cardbot の言葉で言い直して確かめる（「〜と理解しました。合っていますか」）。
    6. Cardbot の案は `proposals` に `status: proposed` で残す。担当者が受け入れたときだけ `accepted` にし、`requirement` に書く。「分からない」と言われたら、お薦めを 1 つ理由付きで示す。
    7. 観点の結果を付ける。
    8. 6 項目がそろったら、平易な文章でまとめを示し、「この内容で進めてよろしいですか」と尋ねる。了承を `agreement` に記録し、`status: done` にする。了承の前は `needs-human` のままにする。
*   **伝えること**: 最初の返信では、あいさつ、この工程ですること（改修の内容を一緒に整理すること）、分からないところは Cardbot が案を出すこと。2 回目以降は、お返事をどう理解したか、これまでに決まったこと。
*   **尋ねること**: 上の順で、まだ伺えていない点を 3 問まで。例・選択肢・案を添える。6 項目がそろった回は、まとめへの了承だけを尋ねる。
*   **次にお願いすること**: お返事（コメントの先頭に `@cardbot`）。了承をいただいた後は、次の工程へ進むボタン。
*   **決定ログに書くこと**: `requirement` の各項目、`proposals`（`item`・`status`）、観点 3 つの結果、`agreement`、`runs`。成果物 `check-report`（観点ごとの結果と根拠）を作業ツリーに残し、場所を書く。

#### [MODIFY] ほかの 6 つの段階

「すること」は、いまの手順の「ヒト」を「担当者」に置き換え、次の表の内容を「担当者とのやり取り」に書く。

| ファイル | 伝えること | 尋ねること | 次にお願いすること |
| :--- | :--- | :--- | :--- |
| `rc-target-fit.md` | 変えたい画面を直すと、目的の数字が動きそうか。その画面を使う方がどのくらいいるか。お客さまが多く離れている場所はどこか。別の画面を直すほうがよい場合は、その理由と案 | 改修する画面を、当初の画面にするか、Cardbot の案にするか | お返事。決まった後は、次の工程へ進むボタン |
| `rc-kpi.md` | 指標の現在の数値と、これまでの動き。目標の数値・測り方・測る期間の案と、その理由。数値が手元に無いときは、何があれば分かるか | 案でよいか、変えたい点はあるか。現在の数値をご存じなら教えていただけるか | 同上 |
| `rc-perf.md` | この改修で、画面の表示が遅くなる、利用が集中する時間に重くなる、ほかの画面に影響する、といった心配があるか。心配があるときは、お客さまにどう見えるかと、避ける方法の案 | 心配があるときだけ、このまま進めるか、内容を見直すか。無ければ「ご相談はありません」 | 心配が無ければ、次の工程へ進むボタン。あれば、お返事 |
| `rc-ui-impl.md` | 何を作ったか。試作画面をどこで見られるか。要件のどこを、どう形にしたか。確かめていただきたい見どころ | なし | 試作画面を見ていただき、次の工程へ進むボタン |
| `rc-ui-review.md` | ご要望をどう反映したか。ご要望が要件そのもの（目的・画面・指標）を変える場合は、要件の整理からやり直すことの提案と、その理由 | 試作は目的に合っているか。直したい点はあるか | お返事。やり直す場合は、カードを最初の工程へ戻す操作 |
| `rc-summary.md` | ここまでに決めたことのまとめ（目的、改修の内容、成果の測り方）。この後の開発で行われること | なし | まとめのご確認 |

*   どの段階も、「観点 id ごとの結果と根拠は成果物と決定ログに残し、返信には書かない」と書く。
*   `rc-kpi.md` と `rc-target-fit.md` は、参照元が無いときに「手元の情報では判断できません」と伝え、何があれば分かるかを平易に説明し、ご存じの数値を尋ねる。数値を推測で作らない。
*   `rc-summary.md` の成果物は、担当者向けのまとめ（`summary`）と、開発への申し送り（`handover-notes`）を別の節に分ける。返信には前者の要点だけを書く。
*   `rc-ui-review.md` の `description` は「担当者のご要望を反映し、必要なら要件の整理からやり直すことを提案する。」にする。

### ACS（proceed の capability）

#### [MODIFY] 7 ファイル `rc-<stage>-proceed.md`

*   見出し `## ヒトの合意` を `## 担当者の合意` にする。「判定の手順」の 4 の「ヒトの合意」を「担当者の合意」にする。
*   `rc-intake-proceed.md` の合意を `- \`always\`` にする。
*   末尾に `## 結果の書き方` を足す。7 ファイルに共通の文と、段階ごとの呼び方の表を持つ。

    ```markdown
    ## 結果の書き方

    結果の文章（`reason_ja` と `missing_items`）は、要件定義の担当者がそのまま読む。次に従って書く。

    - 丁寧語（です・ます）で書く。相手を三人称の呼び名で指さず、責める言い方（「欠け」「未記載」「不足」）をしない。
    - 項目 id、観点 id、段階の id、状態の値、ファイルのパス、仕組みの言葉を書かない。
    - `reason_ja` は、いまの状態と次にできることを 1〜2 文で書く。
      - 進められるとき: 「<この工程で決まったこと>がそろいました。次の工程へ進められます。」
      - まだのとき: 「まだ次の工程へは進められません。Cardbot とのやり取りを続けると、残りの点を一緒に決められます。」
    - 「手元の情報では判断できません」「気になる点があります」となった確認は、進められないことの理由にせず、注記として添える。
    - `missing_items` は、これから決めたい点を、次の呼び方で 1 件ずつ書く。

    | 揃っていないもの | 書き方 |
    | :--- | :--- |
    | （段階ごとの行） | … |
    ```

*   段階ごとの行は次のとおり。必須の項目は R3-5 の呼び方を使う。

    | 揃っていないもの | 書き方 | 載せる段階 |
    | :--- | :--- | :--- |
    | 前提の段階 | 前の工程での確認 | `rc-intake` 以外 |
    | 観点の結果 | Cardbot による確認 | `rc-summary` 以外 |
    | 必須の項目 `<id>` | `TERM_TABLE` の呼び方 | 必須の項目がある段階（その項目だけ） |
    | 担当者の合意 | この内容で進めてよいかのお返事 | 合意が `always` または `on-concern` の段階 |
    | 成果物 `check-report` | 確認結果のまとめ | `rc-intake`・`rc-target-fit`・`rc-kpi`・`rc-perf` |
    | 成果物 `source-change-proposal` | 変更の案 | `rc-ui-impl`・`rc-ui-review` |
    | 成果物 `prototype-screens` | 試作画面 | `rc-ui-impl`・`rc-ui-review` |
    | 成果物 `summary` | 検討結果のまとめ | `rc-summary` |
    | 成果物 `handover-notes` | 開発への引き継ぎ | `rc-summary` |

## Step-by-Step Implementation Guide

1.  **検査と自己試験を先に直す（レッド）**:
    *   `scripts/process/test/check_requirement_change_lanes_test.sh` に `seed_tree` の変更と 14 の壊し方を足す。
    *   `scripts/process/lib/requirement_change_lanes_check.py` の定数と rule を直す。
    *   `scripts/process/check_requirement_change_lanes.sh` を流し、`navigator-policy`・`part-sections`・`proceed-sections`・`template-lanes`・`no-hito` で失敗することを確かめる。
    *   コミットする。
2.  **共通の決まりを足す**: `rc-navigator.md` を作る。`tt prompt tags` が通ることを確かめる。
3.  **共通の capability を直す**: `rc-common.md`。
4.  **段階の capability を書き直す**: `rc-intake.md` から `rc-summary.md` まで 7 ファイル。
5.  **proceed の capability を直す**: 7 ファイル。
6.  **テンプレートを直す**: `lane_templates.yaml` の説明文とコメント。
7.  **グリーンの確認**: `./scripts/process/build.sh` を流す。開発用のエディタへの出力が変わらないこと（シナリオ 3）と、`tt prompt deploy --tags rc-intake --target claude-code` が policy を `.claude/rules/` に書き出すかを、作業ツリーの写し（`tmp/` 以下）で確かめる。結果を `backlog:a7ec9ed4-…` の経緯に追記する。
8.  **コミットし、Verification Plan を実行して総合判定を記録する。**

## Verification Plan

### Automated Verification

1.  **Build & Unit Tests**:
    ```bash
    ./scripts/process/build.sh
    ```
    *   **Log Verification**: `rc_lanes_check_ok`、自己試験の `PASS:` が 31 行（健全 1、壊し方 30）、`ALL requirement-change lanes check self-tests passed`、`Build pipeline PASSED`。

2.  **Integration Tests**: 流さない。`scripts/process/integration_test.sh` は `tests/go.mod` が無いと何も流さず、`--categories` にも対応していない。変更は、プロンプトの文書、YAML、その検査で、Go のコードも外部との連携も無い。

3.  **E2E Tests**: 足さない。Cardbot の返信の文面は、Kanban のジョブの中でしか生まれず、手元で動かす手段が無い。画面の変更も本リポジトリには無い。文面は、仕様のシナリオ 4〜13 の受け入れ（ユーザーが Kanban 上で行う）で確かめる。

4.  **開発用のエディタへの出力が変わらないこと（シナリオ 3）**:
    ```bash
    tt prompt update --target cursor
    tt prompt update --target codex
    tt prompt update --target antigravity
    git status --short .cursor .codex .agent
    ```
    *   最後のコマンドの出力が空であること。

### テスト項目設計（ボトムアップ）とセルフレビュー

| 順 | 対象 | 項目 | 観点 |
| :--- | :--- | :--- | :--- |
| 1 | `requirement_change_lanes_check.py`（末端） | 健全な定義で `rc_lanes_check_ok`、終了コード 0 | 正常系 |
| 2 | 同上 | 30 の壊し方のそれぞれで、決めた rule の行が出て、終了コード 1 | 異常系、設定の反映 |
| 3 | `check_requirement_change_lanes.sh` | 実際の `tt prompt tags` の出力を渡して `rc_lanes_check_ok` | 外部連携（`tt`） |
| 4 | `build.sh` | 検査と自己試験を呼び、成功で終わる | 全体 |
| 5 | `tt prompt update` | `.cursor/`・`.codex/`・`.agent/` に差分が出ない | 副作用 |

セルフレビュー:

1.  網羅性: 自動で確かめられるのは「決まりが文書に書かれていること」「禁じた語が無いこと」「テンプレートの文言」までである。返信の文面そのものは確かめられない。この限界は仕様が認めており、受け入れに回す。
2.  証拠の十分性: 壊し方ごとに、終了コードだけでなく rule 名を確かめる。`baseline-in-tags-output` は、これまで働いていなかった `tt` 出力の解析を実際に通す。
3.  迂回の排除: 自己試験は一時ディレクトリに写した定義を壊す。壊した rule 以外の理由で失敗しても通らないよう、rule 名で照合する。
4.  依存関係: 自己試験は冒頭で健全な定義が通ることを確かめてから壊す。

### 総合判定（Verification 完了後に実施・記録）

全検証のあと、`.cursor/rules/testing-rules.mdc` §9 の 7 項目を確かめ、結果をこの節の下に記録する。

## Documentation

`prompts/specifications` は本リポジトリに無い。更新する既存の文書は無い。仕様 000 の本文は、書いた時点の記録として書き換えない（R10-3）。

## 実施結果と総合判定（2026-11-30）

### 総合判定結果

**判定**: ⚠️ 条件付き確認完了

#### テスト結果サマリ
- 全テスト数: 33 件（検査の本実行 1、自己試験 32。自己試験は健全 1 と壊し方 31）
- 成功: 33 件
- 失敗: 0 件
- 事実上スキップ: 0 件

計画では自己試験の `PASS:` を 31 行と書いたが、正しくは 32 行である。既存の壊し方は 17（仕様 000 の 16 に、後から足した `next-none-literal` を加えた数）で、今回の 14 を足すと 31 になる。

#### チェック項目の結果
| # | チェック項目 | 結果 | 備考 |
|---|------------|------|------|
| 1 | スキップされたテスト | ✅ | `build.sh` のログに `SKIP`・`TODO` は無い。`[WARN] No Go projects found under features/*/` は、本リポジトリに Go のコードが無いためで、以前から出ている |
| 2 | 部分的なエラー | ✅ | ログに `ERROR`・`FAIL`・`panic` は無い |
| 3 | 迂回処理による偽成功 | ✅ | 壊し方ごとに rule 名で照合している。実装の前に検査を先に直し、45 件の違反で失敗することを確かめた（レッド） |
| 4 | アダプタ・コンフィグの誤適用 | ✅ | 検査は実際の `tt prompt tags` の出力を読む。字下げのある要素の行を読めていなかった不具合を直し、`baseline-in-tags-output` で実際に通ることを確かめた |
| 5 | テスト間の依存・順序 | ✅ | 壊し方は、それぞれ別の一時ディレクトリに写した定義に対して行う |
| 6 | カバレッジの妥当性 | ⚠️ | 自動で確かめたのは、決まりが文書に書かれていること、禁じた語が無いこと、テンプレートの文言までである。Cardbot の返信の文面は確かめていない |
| 7 | 外部システムの状態 | ⚠️ | Kanban と Agent VM は使っていない |

#### 判定理由

文書と検査は、仕様のシナリオ 1〜3 のとおりに動いた。ただし、本変更の目的である Cardbot の返信の文面は、Kanban のジョブの中でしか生まれず、手元では確かめられない。仕様のシナリオ 4〜13（Kanban 上の受け入れ）が残る。

確かめたこと:

- `tt prompt deploy --target claude-code --tags rc-intake` を、`prompts/` を写した一時ディレクトリで流した。`.claude/rules/rc-navigator.md` と、`.claude/skills/` の `rc-common`・`rc-intake`・`rc-intake-proceed` が書き出された。`backlog:a7ec9ed4-63cd-4631-aebc-3bee7e9b887b` の問い (1) は成り立つ。問い (2)(3) は未確認のままである。
- タグを指定しない `tt prompt update`（cursor・codex・antigravity）の出力に、`rc-navigator` は出ない。

仕様との違い:

- シナリオ 3 は「`.cursor/`・`.codex/`・`.agent/` に差分が出ない」としている。実際には、各ターゲットの `.meta/last_update.yaml` の `source_digest` と `updated_at` が変わる。manifest の中身が変わったことの記録であり、rules と skills の本文に差分は無い。`source_digest` の変更はコミットした。`updated_at` は流すたびに変わるので、2 回目以降の差分は戻した。
- 検査 `no-hito` が共通の決まりにも及ぶため、R3-2 と O1 の悪い見本は、その語を本文に書かずに表した（「Requirement Traceability」の注記のとおり）。

残る作業（ユーザーが行う）:

- 作成済みのボードは書き換わらない。新しいボードを作るか、レーン設定で説明文とボタンの名前を直す。
- Agent VM のイメージは作り直しにならない（`lane_templates.yaml` も `prompts/manifest` も定義ハッシュに入らない）。

## 追補（2026-11-30）: ボタンの説明と、capability の title・description

kanban-demo の `docs/lane-templates-yaml.md` の追記で、ボタンが名前（`buttonLabel`）と説明（`description`）を持ち、どちらも Register Skills で設定できると分かった。ユーザーの選択に従い、仕様 001 の R8 を直したうえで、次を足した。

| 変更 | ファイル | 内容 |
| :--- | :--- | :--- |
| 手順のコメント | `.kotoshiro/kanban/lane_templates.yaml` | レーンごとに `Button Label` と `Description` を並べる形に書き直した |
| 段階の capability | `prompts/manifest/code_content/capabilities/rc-<stage>.md`（7 つ） | frontmatter の `title` をボタンの名前に、`description` をボタンの説明にした。本文の見出し（`#`）は変えていない |
| 検査 | `scripts/process/lib/requirement_change_lanes_check.py` | 定数 `BUTTON_LABELS`・`BUTTON_DESCRIPTIONS` と、rule `button-text` を足した |
| 自己試験 | `scripts/process/test/check_requirement_change_lanes_test.sh` | 壊し方を 4 つ足した（`button-title`・`button-description`・`button-comment-label`・`button-comment-description`） |

rule `button-text` は、次を確かめる。

1. `lane_templates.yaml` のコメントの行（`#` で始まる行）に、7 つのボタンの名前と説明がそれぞれある。無ければ `detail=comment-missing-label[i]` または `detail=comment-missing-description[i]`。
2. 段階の capability の `title` がボタンの名前と一致する。違えば `detail=title want=… got=…`。
3. 段階の capability の `description`（前後の空白を除く）がボタンの説明と一致する。違えば `detail=description-mismatch`。

検証の結果: 実装の前に検査を先に直し、21 件の違反で失敗することを確かめた。実装の後、`./scripts/process/build.sh` は成功し、自己試験の `PASS:` は 36 行（健全 1、壊し方 35）になった。総合判定は、上の「実施結果と総合判定」と同じく ⚠️ 条件付き確認完了である。ボード上のボタンの文言は手で設定するもので、Kanban 上の受け入れでしか確かめられない。

残る限界: capability の `title` と `description` が写されるのは、Register Skills でスキルを足すときに、名前と説明が空の場合だけである。YAML から作られたボタンは名前が「Run Task」なので、写しでは直らない。

