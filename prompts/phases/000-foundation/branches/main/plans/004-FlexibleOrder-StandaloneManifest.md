# 004-FlexibleOrder-StandaloneManifest

> **Source Specification**: `prompts/phases/000-foundation/branches/main/ideas/004-FlexibleOrder-StandaloneManifest.md`

## Goal Description

要件変更ボードの ACS（`rc-*` の capability と policy `rc-navigator`）を次のとおりに直す。

- 工程の順序を強制しない。前提が欠けていても作業を止めず、警告は 1 度だけ伝える。担当者が自分の判断で進めると言ったときも断らない。
- 前の工程の内容を変える依頼は、後ろの工程で決定ログの前の工程の項目を書き換えない。戻し先の工程とボタンを案内し、カードの説明に記録する。後工程で考えることは、決定ログの `handoffs`（申し送り）に残す。
- 各 capability を単体で読める形にする。「先に読むもの」の節、観点の 1 行の定義、状態の値の 1 行の意味、proceed の「決定ログの見方」を足す。
- 上記を固定する検査 9 件を足し、自己試験を 50 から 70 に増やす。

## User Review Required

None.

（カードの説明（Description）をジョブが書き換える手段は未確認である。仕様 004 の範囲では、手段が使えないときの代替の書き方を併記して実装する。確認は backlog 528b31f6（`tt kdb backlog list` で確認する） で行う。）

## Requirement Traceability

| Requirement (from Spec) | Implementation Point (Section/File) |
| :--- | :--- |
| RA1 順序は推奨である | `rc-navigator.md`「ふるまい」7。検査 `soft-order` |
| RA2 警告は助言である（1 度だけ、業務の言葉、責めない） | `rc-common.md`「前提とやり直し」。`runs` の `note` で警告済みを確かめる |
| RA3 前提が欠けているときの動き方 | `rc-common.md`「前提とやり直し」の書き直し。7 つの段階の「前提」の書き直し。検査 `soft-order` |
| RA4 前の工程の内容を変える依頼は前の工程で行う | `rc-common.md` に節「前の工程の内容を変える依頼」。`rc-ui-review.md`。ほかの 5 つの段階の「すること」の 1 行。検査 `change-prior` |
| RA4 の申し送り（`handoffs`） | `rc-common.md` の決定ログの形と節「申し送り」。6 つの段階（`rc-summary` を除く）の「すること」の 1 行。検査 `handoff-note` |
| RA5 担当者の判断で進めるときは止めない | `rc-common.md`「工程を進める案内」の 6。検査 `user-override` |
| RA6 `rc-navigator` の直し | `rc-navigator.md`「カードの動き方」3 と「ふるまい」7。検査 `soft-order` |
| RA7 範囲外（proceed の「前提の段階」を変えない） | `stage-order`、`stage-requires` の既存の検査と自己試験が、そのまま通ること |
| RB1 参照を読む指示の文にする | 7 つの段階の capability の節「先に読むもの」。検査 `bare-reference`、`read-first` |
| RB2 観点を同じファイルで定義する | 段階の capability と proceed の「観点」。検査 `viewpoint-defined`、`viewpoint-sync` |
| RB3 状態の値の意味を書く | 7 つの段階の「決定ログに書くこと」の冒頭 1 行。検査 `status-gloss` |
| RB4 proceed も単体で読める形にする | 7 つの `*-proceed` の節「決定ログの見方」。`rc-common.md` の段階ブロックに `artifacts` を足す。検査 `proceed-log-guide` |
| RB5 読む指示を明示する | `rc-common.md`「返信」、`rc-navigator.md` の冒頭。検査 `bare-reference` |
| OB1 人が読む手順 | この計画の「単体で読めるかの読み合わせ」（Verification Plan）。再現手順のレポートに含める |
| OB2 tt の include | 実装しない。tt が未対応で、`backlog b0dc5665` の判断（案 a）に従う |
| 検証シナリオ 1〜4（Kanban 上の動作） | 実装しない。ランタイムが本リポジトリに無い。文面と検査で固定し、受け入れで確かめる |
| 検証シナリオ 5 | 読み合わせ（Verification Plan）。検査 `read-first`、`viewpoint-defined`、`status-gloss`、`proceed-log-guide` |
| 検証シナリオ 6 | 自己試験 `viewpoint-sync-drift`、`viewpoint-undefined` |
| 検証シナリオ 7 | 自己試験 `deploy-read-instruction` |

## Proposed Changes

### scripts/process（テストを先に書く）

#### [MODIFY] `scripts/process/test/check_requirement_change_lanes_test.sh`

* **Description**: 新しい rule 9 件の壊し方 19 件と、配布物の確認 1 件を足す。既存の `drop-viewpoint` は、観点の行に定義が付くので、行ごと消す形に直す。期待 `PASS:` 行は現行 50 + 20 = **70**。ヘッダのコメントに「spec 004」を足す。
* **Technical Design**: 既存の `expect_fail_rule <name> <rule> '<python 断片>'` を使う。
* **新しい壊し方**（名前、rule、操作）:

  | 名前 | rule | 操作 |
  | :--- | :--- | :--- |
  | `soft-hard-stop` | `soft-order` | `rc-common.md` の「前提とやり直し」の最初の項目に、「作業を止めない」を「作業しない」へ戻した文を足す |
  | `soft-stage-prereq` | `soft-order` | `rc-kpi.md` の「前提」から「望ましい」を消す（「であること」へ戻す） |
  | `soft-nav-order` | `soft-order` | `rc-navigator.md` の「ふるまい」7 の「強制ではない」を「強制である」に変える |
  | `change-drop-section` | `change-prior` | `rc-common.md` の見出し「前の工程の内容を変える依頼」を「前の工程」に変える |
  | `change-table-wrong` | `change-prior` | 同節の表の 1 行のボタン名を「違う」に変える |
  | `change-ui-review-ref` | `change-prior` | `rc-ui-review.md` から「前の工程の内容を変える依頼」の文字列を取り除く |
  | `handoff-drop-format` | `handoff-note` | `rc-common.md` の `handoffs:` を `notes:` に変える（形の説明からも消す） |
  | `handoff-drop-stage` | `handoff-note` | `rc-perf.md` から「申し送り」の文字列を取り除く |
  | `override-drop` | `user-override` | `rc-common.md` の「工程を進める案内」の 6 から「断らない」を取り除く |
  | `bare-macro` | `bare-reference` | `rc-intake.md` に `{{capability:rc-common}}` だけの行を足す |
  | `read-first-drop-heading` | `read-first` | `rc-kpi.md` の見出し「先に読むもの」を「読むもの」に変える |
  | `read-first-drop-viewpoints` | `read-first` | `rc-perf.md` の `{{capability:rc-perf-viewpoints}}` を、マクロの無い文字列へ変える |
  | `viewpoint-undefined` | `viewpoint-defined` | `rc-ui-review.md` の観点 `i1` の行を、`- \`i1\`` だけにする |
  | `proceed-viewpoint-undefined` | `viewpoint-defined` | `rc-target-fit-proceed.md` の観点 `a1` の行を、`- \`a1\`` だけにする |
  | `viewpoint-sync-drift` | `viewpoint-sync` | `rc-perf-viewpoints.md` の `i2` の見出し語句「画像・データ量」を「画像量」に変える |
  | `gloss-drop` | `status-gloss` | `rc-kpi.md` の「決定ログに書くこと」の冒頭の 1 行を消す |
  | `gloss-altered` | `status-gloss` | 同じ行の「見直しを勧める」を「見直す」に変える |
  | `proceed-guide-drop` | `proceed-log-guide` | `rc-kpi-proceed.md` の見出し「決定ログの見方」を「決定ログ」に変える |
  | `proceed-guide-path-drop` | `proceed-log-guide` | `rc-kpi-proceed.md` の `prompts/requirement-change/decision-log.yaml` を取り除く |

* **配布物の確認 `deploy-read-instruction`**: 一時ディレクトリへ `prompts` を写し、`tt prompt deploy --target claude-code --tags rc-ui-review --workspace <dir>` を流す。`<dir>/.claude/skills/rc-ui-review/SKILL.md` に、次の 3 つの正規表現が、それぞれ 1 行に含まれることを確かめる。
  * `共通の決まり（\.claude/skills/rc-common/SKILL\.md）`
  * `返信の決まり（\.claude/rules/rc-navigator\.md）`
  * `観点の定義（\.claude/skills/rc-perf-viewpoints/SKILL\.md）`
  * 条件を満たせば `pass "deploy-read-instruction"`。`tt` が無いときは `fail`（飛ばさない）。
* **既存の `drop-viewpoint` の直し**:

  ```bash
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
  ```

#### [MODIFY] `scripts/process/lib/requirement_change_lanes_check.py`

* **Description**: 9 件の rule を足し、`viewpoint-coverage` を強め、見出しの定数を直す。ヘッダのコメントに「spec 004」を足す。
* **Technical Design**（定数）:

  ```python
  READ_FIRST_HEADING = "先に読むもの"
  PROCEED_GUIDE_HEADING = "決定ログの見方"
  DECISION_LOG_PATH = "prompts/requirement-change/decision-log.yaml"
  CHANGE_PRIOR_HEADING = "前の工程の内容を変える依頼"
  HANDOFF_HEADING = "申し送り"
  PREREQ_HEADING = "前提とやり直し"
  STAGE_HEADINGS = [
      READ_FIRST_HEADING, "前提", "すること", "観点", DIALOGUE_HEADING, "決定ログに書くこと",
  ]
  PROCEED_HEADINGS = [
      PROCEED_GUIDE_HEADING, "前提の段階", "観点", "必須の項目", AGREEMENT_HEADING,
      "成果物", "判定の手順", "結果の書き方",
  ]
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
  # Stages that name rc-perf-viewpoints in 先に読むもの (those whose viewpoints include i*).
  STAGES_WITH_PERF_VP = ["rc-perf", "rc-ui-impl", "rc-ui-review"]
  # Stages that may leave handoffs (everything except the last stage).
  STAGES_WITH_HANDOFF = STAGE_ORDER[:-1]
  # Stages that point at the change-prior section (everything except the first stage).
  STAGES_WITH_CHANGE_PRIOR = STAGE_ORDER[1:]
  # Stages with prerequisites, whose 前提 says 望ましい.
  STAGES_SOFT_PREREQ = [s for s in STAGE_ORDER if STAGE_REQUIRES[s]]
  BARE_MACRO_RE = re.compile(
      r"^(?:[-*]\s+)?\{\{(?:capability|policy|procedure):[^}]+\}\}\s*$", re.MULTILINE
  )
  MACRO_CAP_RE = re.compile(r"\{\{capability:([a-z0-9-]+)\}\}")
  MACRO_POLICY_RE = re.compile(r"\{\{policy:([a-z0-9-]+)\}\}")
  VP_BULLET_RE = re.compile(r"^-\s+`([^`]+)`[:：]?\s*(.*?)\s*$", re.MULTILINE)
  ```

* **Technical Design**（関数。各関数は `fail(failures, rule, file, detail)` で全違反を出す）:

  ```python
  def viewpoint_defs(section: str) -> list[tuple[str, str]]:
      """Return [(viewpoint id, definition text)] from a 観点 section (id bullets with optional text)."""
      return [(m.group(1), m.group(2)) for m in VP_BULLET_RE.finditer(section)]

  def check_soft_order(root, failures, caps) -> None: ...
  def check_change_prior(root, failures, caps) -> None: ...
  def check_handoff_note(root, failures, caps) -> None: ...
  def check_user_override(root, failures) -> None: ...
  def check_bare_reference(root, failures, caps) -> None: ...
  def check_read_first(failures, caps) -> None: ...
  def check_viewpoint_defs(root, failures, caps) -> None: ...   # viewpoint-defined と viewpoint-sync
  def check_status_gloss(failures, caps) -> None: ...
  def check_proceed_log_guide(failures, caps) -> None: ...
  ```

* **Logic**（rule ごとの条件）:
  * `soft-order`:
    1. `rc-common` の節 `PREREQ_HEADING` が存在し、本文に「作業しない」と「伝えて終わる」を含まず、「作業を止めない」を含む。違反は `detail=hard-stop-wording`、`detail=missing-no-stop`。
    2. `STAGES_SOFT_PREREQ` の各段階の節「前提」が「望ましい」を含む。違反は `detail=prereq-not-soft`。`rc-intake`（前提なし）は対象にしない。
    3. `rc-navigator` の本文に「強制ではない」を含み、節「カードの動き方」に「依頼された作業」を含む。違反は `detail=nav-order-not-soft`。
  * `change-prior`:
    1. `rc-common` に節 `CHANGE_PRIOR_HEADING` がある。本文に「書き換えない」、「戻し先」、「カードの説明」、「`stale` にしない」を含む。
    2. 節の表（`parse_stage_table` と同じ形で、3 列を読む。ただし列は「変えたい内容 | 戻し先の工程 | ボタン」）の各行について、`(戻し先の工程, ボタン)` が `zip(LANE_TITLES, BUTTON_LABELS)` のどれかと一致する。行は 5 つ。違反は `detail=return-table-row[<i>]`。
    3. `STAGES_WITH_CHANGE_PRIOR` の各段階の本文が `CHANGE_PRIOR_HEADING` の文字列を含む。違反は `detail=missing-change-prior-ref`。
  * `handoff-note`:
    1. `rc-common` の本文に、`handoffs`、`for:`、`from:`、`note:`、`date:` がある。節 `HANDOFF_HEADING` がある。
    2. `STAGES_WITH_HANDOFF` の各段階の本文が「申し送り」を含む。
  * `user-override`: `rc-common` の節「工程を進める案内」が、「自分の判断で進める」、「断らない」、「`done` にしたり」を含む。
  * `bare-reference`: `rc-*` の capability と `rc-navigator` の本文に、`BARE_MACRO_RE` に当たる行が無い。
  * `read-first`:
    1. 各段階の capability に節 `READ_FIRST_HEADING` がある。本文に `{{capability:rc-common}}` と `{{policy:rc-navigator}}` がある。
    2. `STAGES_WITH_PERF_VP` の段階には、`{{capability:rc-perf-viewpoints}}` もある。
    3. 節に使った `{{capability:X}}` の X が、frontmatter の `uses_capabilities` に入っている。
    4. 違反の `detail` は `missing-heading`、`missing-ref=<id>`、`missing-uses=<id>`。
  * `viewpoint-defined`:
    1. 段階の capability の節「観点」の id の並びが `STAGE_VIEWPOINTS[stage]` と同じ（`rc-summary` は「なし」）。
    2. 段階の capability と proceed の節「観点」の各 id に、定義の文（空でなく、8 文字以上）が付いている。
  * `viewpoint-sync`:
    1. proceed の各観点の定義が、同じ段階の capability の同じ観点の定義と同じ文である。
    2. `i1`〜`i4` は、`rc-perf-viewpoints` の節「観点」の、その観点の見出し語句（id の後ろから最初の `:` の前まで）を、段階の capability の定義と proceed の定義が含む。
  * `status-gloss`: 各段階の節「決定ログに書くこと」の最初の空でない行が `STATUS_GLOSS` と同じである。
  * `proceed-log-guide`: 各 proceed の本文に節 `PROCEED_GUIDE_HEADING` があり、`DECISION_LOG_PATH` と `PROCEED_READ_KEYS` の 5 つがすべて含まれる。
  * 既存の `viewpoint-coverage` の最後のループ（`viewpoint-text-missing`）は、`i*` の観点でも `rc-perf-viewpoints` を見ずに、段階の capability 自身の本文だけを見る形へ直す。
  * 既存の `proceed-sections` と `part-sections` は、`STAGE_HEADINGS` と `PROCEED_HEADINGS` の定数を直すだけで合わせる。proceed の観点 id の読み出しは `viewpoint_defs` を使う（定義付きの行も id として読む）。
  * 既存の `stage-order` と `stage-requires` は変えない。
  * `main()` の `check_navigator(...)` の後に、新しい 9 つの関数を呼ぶ。

### prompts/manifest（検査をレッドにした後で直す）

#### [MODIFY] `prompts/manifest/code_content/capabilities/rc-common.md`

* **Description**: 決定ログの形、前提の扱い、前の工程の内容を変える依頼、申し送り、工程を進める案内、返信の読む指示を直す。
* **Technical Design / Logic**:
  1. frontmatter の `description` を「決定ログの読み書き、観点の結果、前提が欠けているときの動き方、前の工程の内容を変える依頼、申し送り、返信、コミットの決まり。」に直す。
  2. 決定ログの初回の形に `handoffs: []` を足す。段階ブロックに `artifacts: {}   # 成果物の名前: パス` を足す。`handoffs` の要素の形を示す。

     ```yaml
     handoffs:
       - for: rc-perf            # この申し送りを読む段階の id
         from: rc-target-fit     # 書いた段階の id
         note: "対象の画面が 2 つに増えたので、見積もりは両方の画面について行う。"
         date: "2026-12-02"
     ```
  3. 節「前提とやり直し」を、次の文面に置き換える。

     ```markdown
     ## 前提とやり直し

     - ジョブの開始時に決定ログを読む。この段階の前提の段階（各段階の「前提」に書いてある）が `status: done` でなくても、作業を止めない。担当者に依頼された作業を行う。
     - 前提の情報が欠けているときは、まず担当者にその場で伺って補う。質問は 3 問までにする。
     - 担当者が答えられない、または後回しにしたいときは、その情報に依存する観点を `undeterminable` にし、`evidence` に「前の工程の結果が無いため」と書く。推測で値や判定を埋めない。
     - 前の工程が終わっていない、または `stale` のときは、警告として 1 度だけ伝える。何が決まっていないので何が不確かになるかと、どの工程のどのボタンで補えるかを、担当者の言葉で書く。工程とボタンの名前は、共通の決まり「工程とボタン」の表から取る。段階の id は見せない。責めない。依頼された作業の結果と一緒に、短く書く。伝えたことは、`runs` の `note` に「警告済み: 前の工程の確認」と残し、同じカードでは繰り返さない。
     - `stale` は、見直しを勧める印である。作業を止める理由にしない。
     - 前提が欠けたままでは、この段階を `done` にしない。「完了です」とは言わない（「工程を進める案内」の条件は変えない）。これは完了と言わないだけで、担当者の作業を止めることではない。
     - ある段階の結果を変えたら、その段階を前提にする後続（直接・間接）の `status` をすべて `stale` にする。
     - 同じ段階を再実行するときは、既存の結果を消さず、`runs` に 1 行足す。`trigger` は初回 `first`、前提の変化によるやり直し `upstream-change`、担当者の修正によるやり直し `human-edit`。
     - 担当者の合意が要るのに未記録なら `status: needs-human` にして終わり、次のジョブで合意を記録して続ける。
     ```
  4. 節「前の工程の内容を変える依頼」と節「申し送り」を、「前提とやり直し」の後に置く。

     ```markdown
     ## 前の工程の内容を変える依頼

     担当者の依頼が、前の工程の内容（目的、対象の画面、成果の指標、見積もりなど）を変えるときの決まり。各工程のプロンプトはその工程向けに作られ、前の工程のプロンプトを含まない。そのため、後ろの工程では前の工程の内容を変えない。

     1. 決定ログの前の工程の項目（`requirement`、`agreed`、前の段階の `stages.<id>` の結果）を、この段階で書き換えない。
     2. 担当者の言葉で、依頼を受けたことと、戻し先の工程とボタンを、1 度だけ伝える。戻し先は次の表のとおりにする。カードを戻すのは担当者である。

        | 変えたい内容 | 戻し先の工程 | ボタン |
        | :--- | :--- | :--- |
        | 目的、困りごと、変えたい画面と内容、守りたい条件、成果を測る指標 | 要件登録 | 要件の整理を相談する |
        | 改修する画面（決定） | 目的と改修対象の照合 | 変える画面が目的に合うか確かめる |
        | 現在の数値、目標の数値、測り方、測る期間 | KPIと測定の確定 | 成果の測り方を相談する |
        | 表示の速さの見積もり | 性能リスクの見積もり | 表示の速さへの影響を確かめる |
        | 試作画面の作り直し | UI実装 | 試作画面を作る |

     3. カードの説明（Description）に、変更が必要になったことと戻し先を記録する。カードの説明を書く手段が使えないときは、記録したとは書かない。`runs` の `note` に、記録できなかったことと依頼の要約を残し、返信の本文に依頼の要約と戻し先を書く。
     4. 後ろの段階を `stale` にしない。戻した先の工程が変更を終えたときに、その工程が、前提にする後続を `stale` にする（「前提とやり直し」）。
     5. 前の工程の結論は変えず、後の工程で考えることだけが生まれたときは、次の「申し送り」に残す。

     ## 申し送り

     後の工程で考えることが生まれたとき（前の工程の結論は変えないが、後の工程で確かめるべきこと）は、決定ログの `handoffs` に 1 件足す。

     - 形は `for`（読む段階の id）、`from`（書いた段階の id）、`note`（後の工程で検討すること、1 文）、`date`（日付）である。
     - 前の工程の項目（`requirement`、`agreed`、前の段階の `stages.<id>` の結果）は、申し送りでは書き換えない。
     - ジョブの開始時に、`for` がこの段階の id と同じ申し送りを読み、作業に反映する。反映した申し送りは消さず、`runs` の `note` に「申し送りを反映した」と残す。
     ```
  5. 節「工程を進める案内」に項目 6 を足す。

     ```markdown
     6. 担当者が自分の判断で進めると言ったとき（例: 「このまま次へ進めたい」）は、断らない。まだ決まっていないことと、そのまま進むと何が不確かになるかを、1 度だけ伝える。そのうえで、進め方（どのボタンを押すか、カードを動かせること）を案内する。条件を満たしていないときは、`done` にしたり「完了です」と言ったりしない。担当者の判断で進めることは、`runs` の `note` に残す。
     ```
  6. 節「返信」の最初の項目を、「返信を書く前に、返信の決まり（{{policy:rc-navigator}}）を読み、役割、言葉づかい、項目の呼び方、返信の形に従う。段階ごとの中身は、各段階の「担当者とのやり取り」に従う。」に直す。
  7. 節「コミット」は変えない（`commit-verify` が見る文を残す）。

#### [MODIFY] `prompts/manifest/code_content/policies/rc-navigator.md`

* **Logic**:
  1. 冒頭の段落の後に 1 文を足す。「段階の作業の決まり（決定ログ、前提が欠けているとき、工程を進める案内、保存）は、{{capability:rc-common}} に書いてある。作業の前にそれを読む。」
  2. 「ふるまい」に項目 7 を足す。「工程の順序は推奨であり、強制ではない。前の工程が終わっていなくても、担当者が依頼した作業は行う。気になる点は、警告として 1 度だけ伝え、依頼の実行を断らない。担当者が自分の判断で先へ進めると言ったときも、断らずに進め方を案内する。完了の条件を満たさないときは、完了とは言わない。」
  3. 「カードの動き方」3 を「担当者は、結果にかかわらず、カードを自分で動かせる。前の工程が終わっていないカードが来たときは、依頼された作業を行い、そのうえで、どの工程のどのボタンで補えるかを 1 度だけ伝える（共通の決まり「前提とやり直し」と同じ扱いである）。」に直す。
  4. 「カードの動き方」5 の文（`nav-drop-gate` の壊し方が使う文）は変えない。

#### [MODIFY] 7 つの段階の capability（`rc-intake.md`、`rc-target-fit.md`、`rc-kpi.md`、`rc-perf.md`、`rc-ui-impl.md`、`rc-ui-review.md`、`rc-summary.md`）

* **Logic（共通）**:
  1. タイトルの直後の本文冒頭の `{{capability:…}}` の行（1 行ずつのマクロ）を、次の節に置き換える。観点が `i*` の段階（`rc-perf`、`rc-ui-impl`、`rc-ui-review`）は、3 つ目の項目も置く。

     ```markdown
     ## 先に読むもの

     - 共通の決まり（{{capability:rc-common}}）: 決定ログの形、状態の値、前提が欠けているときの動き方、前の工程の内容を変える依頼、申し送り、工程を進める案内、保存（コミット）の決まりが書いてある。作業の前に必ず読む。
     - 返信の決まり（{{policy:rc-navigator}}）: 担当者への言葉づかい、項目の呼び方、工程とボタンの表、返信の形が書いてある。返信を書くときに従う。
     - 観点の定義（{{capability:rc-perf-viewpoints}}）: `i1` から `i4` の詳しい定義と、見積もりと確かめ直しの違いが書いてある。観点の結果を付けるときに読む。
     ```
  2. 節「前提」（`rc-intake` を除く）を、次の形に置き換える。`rc-ui-impl` は「`rc-kpi` と `rc-perf` が両方」とする。

     ```markdown
     - `rc-intake` が `done` だと望ましい。そうでないときは、作業を止めず、共通の決まりの「前提とやり直し」に従う（足りない情報はその場で伺う）。
     ```

     `rc-intake` の「前提」は変えない。
  3. 節「決定ログに書くこと」の冒頭（見出しの直後）に、`STATUS_GLOSS` と同じ 1 行を置く。その後ろの箇条書きは、そのまま残す。
  4. 節「すること」の末尾に項目を足す（番号は次の番号）。
     * `rc-intake`、`rc-target-fit`、`rc-kpi`、`rc-perf`、`rc-ui-impl`: 「後の工程で考えることが生まれたときは、決定ログの `handoffs` に申し送りを残す。」
     * `rc-target-fit`、`rc-kpi`、`rc-perf`、`rc-ui-impl`、`rc-summary`: 「前の工程の内容を変える依頼を受けたときは、共通の決まりの『前の工程の内容を変える依頼』に従う。」（`rc-ui-review` は下のとおりに別に書く）
  5. 節「観点」の各行に、1 行の定義を付ける。

     | 段階 | 観点の行 |
     | :--- | :--- |
     | `rc-intake` | 既存のまま（定義が付いている） |
     | `rc-target-fit` | 既存のまま（定義が付いている） |
     | `rc-kpi` | 既存のまま（定義が付いている） |
     | `rc-perf` | `i1` から `i4` の 4 行（下の定義）。続けて「この段階では、`i1` から `i4` を見積もる。修正案が無くても、見積もりでよい。」 |
     | `rc-ui-impl`、`rc-ui-review` | `i1`、`i2` の 2 行（下の定義）。続けて「この段階では、修正案に対して `i1` と `i2` を確かめ直す。`i3`（ピーク時の負荷）と `i4`（共通部品への影響）は、修正案で変わったときだけ更新する。」 |
     | `rc-summary` | 「なし」のまま |

     `i1`〜`i4` の定義（段階の capability と proceed で同じ文にする）:

     ```markdown
     - `i1` 呼び出し回数の増加: 改修で API 呼び出し数や取得データ量が増え、表示が遅くならないか。
     - `i2` 画像・データ量: 追加する画像や表示件数が、画面の読み込み時間を延ばさないか。
     - `i3` ピーク時の負荷: 利用が集中する時間帯の流量で、サーバや連携先に過度な負荷がかからないか。
     - `i4` 共通部品への影響: 改修する部品・API を使う他画面にも、性能の悪化が波及しないか。
     ```

     `rc-perf` の「定義は `rc-perf-viewpoints` を読む。」の文は、「詳しい定義は、先に読むもののうち観点の定義にある。」に直す。

* **Logic（`rc-ui-review.md` だけ）**:
  * 「すること」を次の形にする。

    ```markdown
    1. 担当者のご要望（カードのコメント）を修正案へ反映し、`i1` と `i2` を確かめ直す。
    2. ご要望が前の工程で決めた内容（目的、対象の画面、成果の指標など）を変えるなら、この段階では要件を書き換えない。共通の決まりの「前の工程の内容を変える依頼」に従い、戻し先の工程とボタンを案内し、カードの説明に記録する。やり直す場合は、担当者にカードを戻していただく。
    3. 見た目の調整など要件を変えないご要望は、この段階の中で修正案を直す。
    4. 後の工程で考えることが生まれたときは、決定ログの `handoffs` に申し送りを残す。
    5. 担当者の確認の合意を記録する。
    ```
  * 「伝えること」の「ご要望が要件そのもの…」の項目を、「ご要望が前の工程で決めた内容（目的・画面・指標など）を変える場合は、この段階では変えられないことと、その理由（工程ごとに作業の準備が違うため、変更は前の工程で行うこと）、戻し先の工程とボタン。ここまでに決めたことのうち、何を決め直すことになるかも伝える。」に直す。
  * 「次にお願いすること」の「要件の整理からやり直すとき」の項目を、「前の工程の内容を変えるとき: カードを戻し先の工程へ戻し、その工程のボタンを押していただくこと。工程とボタンの名前は、共通の決まりの表から取る。」に直す。

#### [MODIFY] 7 つの `*-proceed` の capability

* **Logic**:
  1. タイトルの直後（「前提の段階」の前）に、節「決定ログの見方」を置く。

     ```markdown
     ## 決定ログの見方

     - 場所: `prompts/requirement-change/decision-log.yaml`（作業ツリーにあるもの。カードのブランチの先頭を読む）。
     - 読む項目:
       - `stages.<段階の id>.status`: この段階の状態（`needs-human`、`done`、`stale`）。
       - `stages.<段階の id>.viewpoints.<観点の id>.result`: 観点の結果（`ok`、`concern`、`undeterminable`）。
       - `stages.<段階の id>.agreement`: 担当者の合意（`decision` と `at`）。
       - `stages.<段階の id>.artifacts`: 成果物のパス。
       - `requirement`: 要件の項目。`agreed` に、決まった画面、KPI の数値、測り方、測る期間がある。
     - 段階の id は、この capability の `tags` に書いてある段階である。
     ```
  2. 節「観点」の各行に、同じ段階の capability と同じ定義文を付ける（`rc-intake-proceed`、`rc-target-fit-proceed`、`rc-kpi-proceed`、`rc-perf-proceed`、`rc-ui-impl-proceed`、`rc-ui-review-proceed`）。`rc-summary-proceed` は「なし」のまま。
  3. 他の節と文は変えない（既存の自己試験の壊し方が使う文を残す）。

#### [MODIFY] `prompts/manifest/code_content/capabilities/rc-perf-viewpoints.md`

* 節「観点」の見出し語句と意味は変えない。段階の capability の定義との同期は、検査 `viewpoint-sync` が見る。段階名（`rc-perf` など）の言葉を、「見積もりと確かめ直し」の節に残す。

## Step-by-Step Implementation Guide

1. **検査の自己試験を先に直す（レッド）**:
   * Edit `scripts/process/test/check_requirement_change_lanes_test.sh`: 既存の `drop-viewpoint` を直し、新しい壊し方 19 件と `deploy-read-instruction` を足す。
   * Edit `scripts/process/lib/requirement_change_lanes_check.py`: 定数、`viewpoint_defs`、9 つの関数、`main()` の呼び出し、`viewpoint-coverage` の強化、`STAGE_HEADINGS`、`PROCEED_HEADINGS` を直す。
   * 現行の manifest に対して `./scripts/process/check_requirement_change_lanes.sh --repo-root .` を流し、新しい rule がすべて失敗することを確かめ、レッドを計画書に記録する。
2. **共通の決まりと policy を直す**: `rc-common.md`、`rc-navigator.md` を、上のとおりに直す。
3. **7 つの段階の capability を直す**: 先に読むもの、前提、観点の定義、状態の値の 1 行、すること（申し送り、前の工程の内容を変える依頼）。`rc-ui-review.md` は個別の直しも行う。
4. **7 つの `*-proceed` を直す**: 「決定ログの見方」と観点の定義。
5. `./scripts/process/check_requirement_change_lanes.sh --repo-root .` が `rc_lanes_check_ok` になることを確かめる（グリーン）。
6. `./scripts/process/build.sh` を流す。
7. 手元の一時ディレクトリで `tt prompt deploy --target claude-code --tags rc-ui-review` を流し、配布物に読む指示の文が入ることを確かめ、一時ディレクトリを消す。
8. 単体で読めるかの読み合わせ（Verification Plan）を行う。
9. コミット、遠方知識の記録、`git push`。総合判定を本計画に追記する。

## Verification Plan

### Automated Verification

1. **Build & Unit Tests**:

   ```bash
   unset MSYS_NO_PATHCONV
   ./scripts/process/build.sh
   ```

   * ログの確認: `rc_lanes_check_ok`、自己試験の `PASS:` が 70 行（`healthy repository` を含む）、`Build pipeline PASSED`。

2. **Integration Tests**: 流さない。理由は、この変更が文面の ACS と検査だけで、`tests/go.mod` が無く、`integration_test.sh` の対象のカテゴリが無いため。
3. **E2E Tests**: 足さない。理由は、Kanban のランタイムが本リポジトリに無く、検証シナリオ 1〜4 は Kanban 上でしか実行できないため。文面と検査で固定し、受け入れで確かめる。

### 先に書く試験（レッド記録）

| 試験名 | 想定 | レッド記録 |
| :--- | :--- | :--- |
| `check_requirement_change_lanes.sh`（現行の manifest に対して） | 新しい rule 9 件がすべて失敗する | 検査を直したあと manifest を直す前に流すと、`rc_lanes_check_failed count=107` で終了コード 1 になった。落ちた rule は `soft-order`（10 件）、`change-prior`（7 件）、`handoff-note`（11 件）、`user-override`（3 件）、`bare-reference`（7 件）、`read-first`（7 件）、`viewpoint-defined`（26 件）、`viewpoint-sync`（8 件）、`status-gloss`（7 件）、`proceed-log-guide`（7 件）で、9 件の rule がすべて含まれた（`viewpoint-defined` と `viewpoint-sync` は 2 つの rule に分かれる）。既存の rule は落ちなかった |
| 自己試験の新しい壊し方 19 件 | 現行の検査が直る前は、`rule=` の行が出ずに失敗する | 健全な状態の検査が、manifest を直す前は失敗するため、自己試験は最初の `healthy repository` で終了する（壊し方に進めない）。manifest を直した後に流し、19 件がすべて期待の rule で落ちることを確かめた |
| `deploy-read-instruction` | 現行の manifest では、読む指示の文が無いので失敗する | manifest を直す前は、配布物に読む指示の文（`共通の決まり（…）` の形）が無いので、この確認は成立しない（自己試験が `healthy repository` で先に止まる）。manifest を直した後は通る |

### 単体で読めるかの読み合わせ（OB1、検証シナリオ 5）

自動の検査が通った後、次の 4 つに、各ファイルを単体で読んで答えられるかを、人が確かめる。対象は 7 つの段階の capability と 7 つの proceed の、合計 14 ファイル。

1. この段階（または proceed）で何をするか。
2. 出てくる観点の id と状態の値が、何を意味するか。
3. 決定ログがどこにあり、何をどこへ書く（読む）か。
4. ほかに何を、いつ、何のために読むか。

結果は、再現手順のレポートに表にして残す。

### テスト項目設計セルフレビュー

1. **網羅性**: 9 件の rule、それぞれに壊し方を 2 件（`user-override` と `viewpoint-sync` は 1 件）。仕様の要件 RA1〜RA6、RB1〜RB5 を、rule に対応づけた（Requirement Traceability）。
2. **証拠の十分性**: 壊し方ごとに、期待する `rule=` の名前が出力に含まれることを照合する。
3. **迂回排除**: 検査は一時ディレクトリの写しを壊して流す。実リポジトリを壊さない。`deploy-read-instruction` は、実際の `tt prompt deploy` の出力を読む。
4. **依存関係**: 先に健全な状態で通ることを確かめ（`healthy repository`）、そのあとに壊し方を流す。
5. **既存の試験**: 既存の壊し方 49 件のうち、`drop-viewpoint` だけを、定義付きの行に合わせて直す。それ以外は変えずに通す。
6. **範囲外**: Kanban 上の動作（検証シナリオ 1〜4）、Agent VM がパス行の先を開くか、カードの説明を更新する手段は、本リポジトリでは確かめられない。`backlog b0dc5665`、`backlog a7ec9ed4`、backlog 528b31f6（`tt kdb backlog list` で確認する） で追う。

### 総合判定

Verification の後に、`.cursor/rules/testing-rules.mdc` の §9 に従って、本計画の末尾に記録する。

## Documentation

更新する `prompts/specifications` の文書は無い。

### 総合判定結果

#### テスト結果サマリ

| 項目 | 結果 |
| :--- | :--- |
| `./scripts/process/build.sh` | `Build pipeline PASSED` |
| 要件変更の検査 | `rc_lanes_check_ok` |
| 自己試験（`check_requirement_change_lanes_test.sh`） | `PASS:` が 70 行（既存 50 + 新規 20）、`ALL requirement-change lanes check self-tests passed` |

#### チェック項目の結果

* 既存の 49 件の壊し方は、`drop-viewpoint` の 1 件を直した以外は、変えずに通った。
* 新しい rule 9 件は、壊し方 19 件と配布物の確認 1 件で固定した。
* 配布物の確認は、実際の `tt prompt deploy --target claude-code --tags rc-ui-review` の出力を読んだ。

#### 判定理由

仕様 004 の要件のうち、文面と検査で固定できるもの（RA1〜RA7、RB1〜RB5）は、自動の検査で確かめた。Kanban 上の動作（検証シナリオ 1〜4）と、読み合わせ（OB1）は、再現手順のレポートと受け入れで確かめる。
