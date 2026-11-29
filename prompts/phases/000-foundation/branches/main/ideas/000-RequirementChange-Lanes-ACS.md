# 000 要件変更レーン（分解版）: Kanban テンプレート、ACS の部品、completion の Manifest

## 背景 (Background)

### 顧客が想定するレーン

顧客は PoC のトライアルで、軽い要件変更を対象に、要件登録から検証環境への反映までを 4 つのレーンで AI と対話しながら進めることを想定している。顧客の資料の内容は次のとおりである。

| | 要件登録 | UI実装 | UIプロトタイプ確認 | 検討内容まとめ（設計・実装方針） |
| :--- | :--- | :--- | :--- | :--- |
| ヒトによる Input | ビジネス要件として 3 つを入力する。目的・目指す状態、解決したい課題、具体のビジネス要件 | なし | ビジネス要件を満たしているか確認し、必要に応じて追加の要件を指示する | なし |
| AI による Input のチェック（要件観点） | どの画面に対してどんな改修をしたいか。なぜそれが必要か | なし | 追加要件が発生する場合、要件登録時と同様のサイクルを回す | なし |
| AI による Input のチェック（実装観点） | ア: 目的と改修内容がリンクしているか（本番統計データから判断）。イ: 改修における性能面の懸念がないか。ウ: 改修後の KPI が明確になっているか（KPI 測定方法・目標状態を提案） | なし | 同上 | なし |
| Output | 上記チェック観点での確認結果 | ソースコードの修正案、プロトタイプ画面案 | ソースコードの修正案、プロトタイプ画面案 | 検討内容・方針まとめ、次工程以降申し送り |

### 実装観点のチェック（ア・イ・ウ）

顧客の資料は、ア・イ・ウのそれぞれに 4 つの観点を挙げる。本仕様では、観点に `a1`〜`a4`（ア）、`i1`〜`i4`（イ）、`u1`〜`u4`（ウ）の id を付ける。

**ア: 要件の目的と改修内容が実データ上でつながっているかを確認し、効果の出にくい改修を防ぐ**

- ありがちな課題: 目的と改修内容がずれた要件が定義され、実装されたが思ったような効果が出ない。例: CVR 向上のため画面内のボタン位置を変えたいが、その画面の流入が少なく、離脱が手前の画面に集中している場合、手前の画面を改修しない限り抜本的な CVR の改善に繋がらない。
- チェック実現の要素: 要件から目的・指標・画面を抽出し、画面関連知識 DB の画面遷移と、統計データの流入数・離脱率を突き合わせて判定する。改修前の基準値と測定方法は決定ログに残し、後から効果を検証できるようにする。

| id | 観点名 | 概要 |
| :--- | :--- | :--- |
| `a1` | 目的と対象画面の整合 | 目的の指標（CVR など）を、改修する画面・要素で実際に動かせるかを確認する |
| `a2` | 改修画面の流入量 | 改修画面に入るユーザ数が全体に比べて少なく、効果が出にくくないかを統計データで確認する |
| `a3` | 離脱ポイントの位置 | 離脱が最も多い画面を遷移図と統計データで特定し、離脱が最も多い画面よりも深い階層の画面を修正しようとしている場合、階層が手前の離脱が多い画面の改修を提案する |
| `a4` | 効果の測定可能性 | 改修前の基準値と改修後の測定方法があり、目的への効果を後から検証できるかを確認する |

**イ: 改修が表示速度や既存機能の性能を悪化させないかを確認し、リリース後の性能劣化を防ぐ**

- ありがちな課題: 見た目の小さな改修でも、データ取得や画像の追加で画面が重くなり、利用者の体感が悪化する。例: 商品画面にレコメンド枠を追加したいが、表示のたびに API を複数回呼ぶ設計になり、初期表示が遅くなる。
- チェック実現の要素: ソースコードの有向グラフで改修箇所の呼び出し・依存関係を洗い出し、統計データの画面別アクセス数・時間帯別の流量と突き合わせて判定する。性能の基準値（目標秒数など）は既存設計書 DB から参照する。

| id | 観点名 | 概要 |
| :--- | :--- | :--- |
| `i1` | 呼び出し回数の増加 | 改修で API 呼び出し数や取得データ量が増え、表示が遅くならないかを確認する |
| `i2` | 画像・データ量 | 追加する画像や表示件数が、画面の読み込み時間を延ばさないかを確認する |
| `i3` | ピーク時の負荷 | 利用が集中する時間帯の流量で、サーバや連携先に過度な負荷がかからないかを確認する |
| `i4` | 共通部品への影響 | 改修する部品・API を使う他画面にも、性能の悪化が波及しないかを確認する |

**ウ: 改修後に何をどう測れば成功と言えるかを決め、KPI の測定方法と目標状態を提案する**

- ありがちな課題: 改修の目的は書かれていても、成功を測る KPI や目標値が決まらないまま実装され、効果を判断できない。例: 「使いやすくする」目的でメニューを変えたが、何を測るか決めていなかったため、改修前後で比較できず効果が分からない。
- チェック実現の要素: 要件から目的と KPI 候補を抽出し、統計データで現状値と過去の推移を取得して目標値を提案する。合意した KPI・測定方法・期間は決定ログに残し、リリース後の効果測定に引き継ぐ。

| id | 観点名 | 概要 |
| :--- | :--- | :--- |
| `u1` | KPI の定義 | 目的に対応する KPI（CVR・利用率など）が、要件の中で 1 つに定まっているかを確認する |
| `u2` | 現状値の把握 | 改修前の KPI の値を統計データで取得し、比較の基準値として示せるかを確認する |
| `u3` | 目標状態の妥当性 | 目標値が、現状値と過去の改修実績から見て達成可能な水準かを確認する |
| `u4` | 測定方法と期間 | どのデータで、いつからいつまで測るかが決まり、取得できる状態かを確認する |

### 顧客の 4 レーンの課題

顧客の「要件登録」は、1 つのレーンに 12 の観点と要件観点の確認を詰め込んでいる。次の 3 点が問題になる。

1. **観点の間に順序の依存がある。** `a1` は「目的の指標を動かせるか」を見るので、KPI が 1 つに定まっていること（`u1`）が前提になる。`a3` は改修対象の画面を変える提案を出すので、合意すると、その画面を前提にしたイの依存関係と `u2` の現状値がやり直しになる。12 の観点を並べて 1 回で流すと、この手戻りが起きる。
2. **チェックリストにするだけでは足りない観点がある。** `a1`・`a3`・`u3` は AI が代案や目標値を出し、ヒトが合意する観点である。結果が要件そのものを変えるので、ヒトの合意を挟む場所が要る。
3. **実装が無いと確定しない観点がある。** `i1` と `i2` は、要件登録の時点では見積もりしかできない。ソースコードの修正案が出た後に確かめる必要があるが、顧客の資料では UI実装より後に AI のチェックが無い。

### 決めた進め方（2026-11-29、ユーザーとの議論）

- 要件登録を段階に割った **分解版** のテンプレートを先に作る。分解は 4 段階までとし、観点ごとには割らない。
- 顧客の資料どおりの 4 レーンにまとめた **統合版** は、分解版で境目の役立ち方を観察してから作る。今回の対象外である（`backlog:b70f9bf1-406b-4cf9-8aae-5fc2c1de1d88`）。
- ACS と completion の Manifest は、統合版でそのまま使える形で用意する。

### 本リポジトリの現状

- [`.kotoshiro/kanban/lane_templates.yaml`](.kotoshiro/kanban/lane_templates.yaml) には `general-task`（6 レーン）だけがある。レーンに `acsTags` が無く、ジョブは素の harness で動く。
- ACS のタグは `baseline` と `external-agent` の 2 つである（`tt prompt tags`）。`baseline` は本リポジトリの開発用の手順（仕様書の作成など）で、要件変更のレーンで使う内容ではない。
- completion の Manifest に当たる定義は、本リポジトリに無い。
- Kanban 側の実装（kanban-demo）は本リポジトリから参照できない。このため、`acsTags` の書式、completion の Manifest の書式、レーンとカードの動作は確かめていない。確かめていない点は「未確認の点」にまとめた。

## 要件 (Requirements)

### 用語

| 用語 | 意味 |
| :--- | :--- |
| 段階 | 要件変更の作業の単位。前提、すること、完了条件を持つ。本仕様では 7 つある |
| レーン | Kanban のボードの列。1 つ以上の段階を割り当てる。分解版では 1 レーンに 1 段階である |
| 部品 | 段階ごとの ACS。`prompts/manifest/code_content/` に置く procedure または capability |
| 決定ログ | カードごとの記録。要件、観点ごとの結果、ヒトの合意、段階の実行の履歴を持つ |

### 必須要件

- **R1 テンプレート**: `.kotoshiro/kanban/lane_templates.yaml` に、テンプレート `requirement-change` を足す。レーンは次の 7 つで、この順に並べる。`general-task` は変えない。

  | # | レーンの title | 段階（`acsTags`） | カードの作成 |
  | :--- | :--- | :--- | :--- |
  | 1 | 要件登録 | `rc-intake` | できる |
  | 2 | 目的と改修対象の照合 | `rc-target-fit` | できない |
  | 3 | KPIと測定の確定 | `rc-kpi` | できない |
  | 4 | 性能リスクの見積もり | `rc-perf` | できない |
  | 5 | UI実装 | `rc-ui-impl` | できない |
  | 6 | UIプロトタイプ確認 | `rc-ui-review` | できない |
  | 7 | 検討内容まとめ | `rc-summary` | できない |

  レーン数を 7 とすることは仮の決定である（`backlog:dd994b8f-78b6-4282-82a2-76bf8d3a2316`）。

- **R2 段階の内容**: 7 つの段階は、次のことを行う。

  | 段階 | AI がすること | 担当する観点 | ヒトがすること |
  | :--- | :--- | :--- | :--- |
  | `rc-intake` 要件の構造化 | ビジネス要件から、目的、解決したい課題、対象の画面、改修の内容、KPI を抽出する。欠けや曖昧さを指摘する | 要件観点（どの画面にどんな改修か、なぜ必要か）、`u1` | ビジネス要件を入力し、欠けを補う |
  | `rc-target-fit` 目的と改修対象の照合 | 目的の指標と改修対象の画面を、画面遷移と統計データに照らす。対象の画面を変えるべきなら代案を出す | `a1` `a2` `a3` | 改修対象の画面を確定する |
  | `rc-kpi` KPIと測定の確定 | KPI の現状値と過去の推移を取り、目標値、測定方法、測定の期間を提案する | `u2` `u3` `u4` `a4` | KPI、目標値、測定方法、期間に合意する |
  | `rc-perf` 性能リスクの見積もり | 確定した改修対象について、呼び出しと依存の関係、流量、性能の基準値から、性能の懸念を見積もる | `i1` `i2` `i3` `i4` | 懸念がある場合だけ、進めるかを決める |
  | `rc-ui-impl` UI実装 | ソースコードの修正案とプロトタイプ画面案を作る。修正案に対して `i1` と `i2` を確かめ直す | `i1` `i2`（確かめ直し） | なし |
  | `rc-ui-review` UIプロトタイプ確認 | ヒトの追加の指示を修正案に反映し、`i1` と `i2` を確かめ直す。指示が要件を変えるなら、要件の構造化からやり直すことを提案する | `i1` `i2`（確かめ直し） | ビジネス要件を満たすかを確かめ、必要なら追加の要件を指示する |
  | `rc-summary` 検討内容まとめ | 決定ログから、検討内容と方針、次工程への申し送りをまとめる | なし | なし |

  - 要件観点の 2 つには、`requirement-what`（どの画面にどんな改修か）と `requirement-why`（なぜ必要か）の id を付ける。
  - `a4` は `u2`・`u4` と同じ確認（基準値と測定方法があるか）なので、`rc-kpi` で 1 回だけ行う。
  - `i1` と `i2` は、`rc-perf` では要件からの見積もり、`rc-ui-impl` と `rc-ui-review` では修正案に対する確認である。顧客の資料には無い追加である。

- **R3 段階の依存**: 段階は、前提の段階が完了していて、その結果が古くなっていないときだけ始める。前提は次のとおりである。

  | 段階 | 前提の段階 |
  | :--- | :--- |
  | `rc-intake` | なし |
  | `rc-target-fit` | `rc-intake` |
  | `rc-kpi` | `rc-target-fit` |
  | `rc-perf` | `rc-target-fit` |
  | `rc-ui-impl` | `rc-kpi`、`rc-perf` |
  | `rc-ui-review` | `rc-ui-impl` |
  | `rc-summary` | `rc-ui-review` |

  ある段階の結果が変わったとき（例: `rc-target-fit` で改修対象の画面が変わった）、その段階を前提にする段階の結果は、すべて「古い」とする。古い段階は、やり直すまで完了と扱わない。

- **R4 部品**: 段階ごとの ACS を、`prompts/manifest/code_content/` に部品として置く。
  1. 段階ごとに procedure を 1 つ作る。id とタグは段階の id と同じにする（例: `rc-target-fit`）。
  2. 2 つ以上の段階が使う内容は capability にする。全段階に共通の決まり（`rc-common`）と、イの観点の定義（`rc-perf-viewpoints`）の 2 つである。capability には、それを使う段階のタグをすべて付ける。
  3. 部品に `baseline` のタグを付けない。開発用のエディタ（`.cursor/` など）には配られないようにするためである。
  4. 部品の本文は日本語で書く（`prompts/` 配下の決まり）。

- **R5 completion の Manifest**: 段階ごとの完了条件を、completion の Manifest に宣言する。段階ごとに次を持つ。

  | 項目 | 内容 |
  | :--- | :--- |
  | 前提の段階 | R3 の表 |
  | 観点 | その段階が結果を出すべき観点の id |
  | 必須の項目 | 決定ログに埋まっているべき項目（例: `rc-intake` なら目的、課題、対象の画面、改修の内容、KPI の名前） |
  | ヒトの合意 | `always`（必ず要る）、`on-concern`（懸念のある観点があるときだけ要る）、`never`（要らない）のどれか |
  | 成果物 | その段階が残すもの（例: `rc-ui-impl` ならソースコードの修正案とプロトタイプ画面案） |

  段階は、次をすべて満たしたときに完了とする。
  1. 前提の段階がすべて完了していて、古くない。
  2. 観点のすべてに結果（R7）と根拠がある。
  3. 必須の項目がすべて埋まっている。
  4. ヒトの合意が要る場合、合意が決定ログにある。
  5. 成果物がある。

  ヒトの合意は、`rc-target-fit`・`rc-kpi`・`rc-ui-review` が `always`、`rc-perf` が `on-concern`、ほかは `never` とする。

  書式と置き場所は確かめていない（`backlog:ba1e726b-016a-4f87-846b-8b41b4e86ba9`）。

- **R6 決定ログ**: 段階の間の受け渡しは、決定ログだけで行う。決定ログは次を持つ。
  1. 要件: 目的・目指す状態、解決したい課題、具体のビジネス要件、対象の画面、改修の内容、KPI。
  2. 段階ごとの状態: 未着手、ヒト待ち、完了、古い、のどれか。
  3. 観点ごとの結果、根拠、使った参照元。
  4. AI の提案（改修対象の代案、目標値、測定方法など）。
  5. ヒトの合意: 受け入れた、変えた、退けた、のどれかと、その内容、時刻。
  6. 段階の実行の履歴: 開始と終了の時刻、実行のきっかけ（初回、前提の変化によるやり直し、ヒトの修正によるやり直し）。
  7. 合意した KPI、基準値、測定方法、測定の期間。リリース後の効果測定に引き継ぐためである。

  置き場所と、レーンをまたいで引き継ぐ方法は確かめていない（`backlog:d682d911-713f-4d24-83db-472c839c2558`）。

- **R7 観点の結果と参照元**:
  1. 観点の結果は、「問題なし」「懸念あり」「判定不能」の 3 つのどれかにする。
  2. 部品は、参照元（統計データ、画面遷移の知識 DB、ソースコードの有向グラフ、設計書 DB）の場所を設定から受け取る。部品の本文に、特定の場所や顧客のデータの中身を書かない。
  3. 観点に必要な参照元が無いとき、結果は「判定不能」とし、足りない参照元を根拠に書く。数値や遷移を推測で作らない。
  4. 「懸念あり」と「判定不能」は、ヒトへの報告に必ず含める。

  参照元が PoC で用意されるかは決まっていない（`backlog:17915259-ac4b-4f50-91a4-a374dee5b7f6`）。用意されるまで、データの照合に当たる観点（`a2` `a3` `u2` `u3` `i3` など）は「判定不能」になる。

- **R8 やり直せること**: 部品は、始めるときに決定ログを読み、その段階の状態から続きを行う。同じ段階を 2 回流しても、前の結果を壊さず、履歴に 1 行足すだけにする。1 つのレーンの中で AI がヒトに聞き返せない場合でも、ヒト待ちで終わり、ヒトの答えの後に流し直せば続けられるようにするためである（`backlog:e5768111-2ed4-4e68-8b2a-4b3cadee1d24`）。

- **R9 追加の要件**: `rc-ui-review` でヒトが追加の要件を指示し、それが目的、対象の画面、KPI のどれかを変える場合、`rc-intake` からやり直す。顧客の資料の「要件登録時と同様のサイクルを回す」に当たる。変えない場合（見た目の調整など）は、`rc-ui-review` の中で修正案を直す。

- **R10 統合版への備え**: 部品と completion の Manifest は、統合版でそのまま使える形にする。
  1. 部品と Manifest の単位は段階である。レーンを単位にしない。
  2. 部品の本文は、レーンの名前、レーンの番号、カードの移動に触れない。前の作業の結果は、決定ログから読む。
  3. レーンの完了条件は、そのレーンに割り当てた段階の完了条件をすべて合わせたものとする。レーンごとの完了条件を別に書かない。
  4. ヒトの合意は、段階の完了条件として表す。レーンの境目として表さない。
  5. タグは段階の id と同じにする。レーンに段階を割り当てることは、そのタグを `acsTags` に並べることだけで済むようにする。
  6. 段階の順序は、Manifest の「前提の段階」から導ける。統合版で足す「実行順の手順」の部品が、順序を別に持たなくて済むようにするためである。

- **R11 統合の判断材料**: 境目（段階と次の段階の間）ごとに、次を決定ログから数えられるようにする。
  1. ヒトが内容を変えた回数: その段階の合意が「変えた」または「退けた」だった回数。
  2. 後続のやり直しの回数: その段階の結果が変わったことで、後の段階が古くなった回数。
  3. 待ち時間: その段階がヒト待ちになってから、合意までの時間。

- **R12 検査**: R1・R3・R4・R5・R10 を確かめる検査スクリプトと、その自己試験を作り、`scripts/process/build.sh` から毎回流す。違反はすべて出し、終了コード 1 で終わる。前提（`python3`、PyYAML、`tt`）が無いときは、検査を飛ばさずに失敗にする。

### 任意要件

- **O1 集計**: 複数のカードの決定ログから、R11 の 3 つの値を境目ごとに集計するスクリプト。統合の検討を始めるときまでに作ればよい。

### 対象外

- 統合版のテンプレートと、4 段階を順に実行する手順の部品（`backlog:b70f9bf1-406b-4cf9-8aae-5fc2c1de1d88`）。
- 参照元のデータそのもの（統計データ、画面遷移の知識 DB、ソースコードの有向グラフ、設計書 DB）の用意と、PoC 用の見本データの作成。
- Kanban 側（kanban-demo）の変更。
- `general-task` のレーンへの `acsTags` の付与。
- `baseline` の ACS を Flutter 向けに直すこと。
- push と PR。ユーザーが指示したときに行う。

## 実現方針 (Implementation Approach)

### 全体の構成

```mermaid
flowchart LR
  subgraph tpl ["lane_templates.yaml（requirement-change）"]
    l1["要件登録"] --> l2["目的と改修対象の照合"] --> l3["KPIと測定の確定"] --> l4["性能リスクの見積もり"] --> l5["UI実装"] --> l6["UIプロトタイプ確認"] --> l7["検討内容まとめ"]
  end
  subgraph acs ["ACS の部品（prompts/manifest）"]
    p["段階ごとの procedure 7 つ"]
    c["capability: rc-common、rc-perf-viewpoints"]
  end
  subgraph cm ["completion の Manifest"]
    m["段階ごとの前提と完了条件"]
  end
  log["決定ログ（カードごと）"]
  tpl -->|"acsTags = 段階の id"| acs
  tpl -->|"段階の id で引く"| cm
  acs -->|"読み書き"| log
  cm -->|"完了条件が指す項目"| log
```

レーンと段階を結ぶのは、段階の id（= タグ）だけである。段階の中身（部品）、完了条件（Manifest）、受け渡し（決定ログ）は、どれもレーンを知らない。

### 段階の依存

```mermaid
flowchart LR
  intake["rc-intake"] --> fit["rc-target-fit"]
  fit --> kpi["rc-kpi"]
  fit --> perf["rc-perf"]
  kpi --> impl["rc-ui-impl"]
  perf --> impl
  impl --> review["rc-ui-review"]
  review --> summary["rc-summary"]
  review -.->|"要件を変える追加の指示"| intake
```

`rc-kpi` と `rc-perf` は互いに依存しない。分解版では `rc-kpi` を先に並べる。ヒトの合意が必ず要る段階を先に済ませるためである。この 2 つは、統合の最初の候補になる。

### 1. テンプレート

`.kotoshiro/kanban/lane_templates.yaml` の `templates` に `requirement-change` を足す。`acsTags` の書式は確かめていないので、次は仮の形である（`backlog:07d507dc-651b-41f8-a781-99abde97d2cf`）。

```yaml
  requirement-change:
    title: Requirement change (decomposed)
    description: Seven-lane workflow for light requirement changes. Each lane runs one stage; acsTags name the stage.
    lanes:
      - title: 要件登録
        allowCardCreate: true
        acsTags: [rc-intake]
      - title: 目的と改修対象の照合
        acsTags: [rc-target-fit]
      - title: KPIと測定の確定
        acsTags: [rc-kpi]
      - title: 性能リスクの見積もり
        acsTags: [rc-perf]
      - title: UI実装
        acsTags: [rc-ui-impl]
      - title: UIプロトタイプ確認
        acsTags: [rc-ui-review]
      - title: 検討内容まとめ
        acsTags: [rc-summary]
```

`lane_templates.yaml` は Agent VM の定義ハッシュに入らないので、この変更で Repository definition 層のイメージは作り直しにならない。

### 2. ACS の部品

| ファイル（`prompts/manifest/code_content/` から） | kind | タグ | 内容 |
| :--- | :--- | :--- | :--- |
| `procedures/rc-intake.md` | procedure | `rc-intake` | 要件の構造化 |
| `procedures/rc-target-fit.md` | procedure | `rc-target-fit` | 目的と改修対象の照合（`a1`〜`a3`） |
| `procedures/rc-kpi.md` | procedure | `rc-kpi` | KPI と測定の確定（`u2`〜`u4`、`a4`） |
| `procedures/rc-perf.md` | procedure | `rc-perf` | 性能リスクの見積もり |
| `procedures/rc-ui-impl.md` | procedure | `rc-ui-impl` | UI 実装 |
| `procedures/rc-ui-review.md` | procedure | `rc-ui-review` | UI プロトタイプ確認 |
| `procedures/rc-summary.md` | procedure | `rc-summary` | 検討内容まとめ |
| `capabilities/rc-common.md` | capability | 7 つすべて | 決定ログの読み書き、観点の結果の 3 値、参照元が無いときの扱い、やり直しの決まり |
| `capabilities/rc-perf-viewpoints.md` | capability | `rc-perf` `rc-ui-impl` `rc-ui-review` | イの観点（`i1`〜`i4`）の定義と、見積もりと確認の違い |

- procedure の本文は、どれも同じ見出しで書く。「前提」（決定ログから読む項目）、「すること」、「観点」（id ごとの確かめ方）、「ヒトへの報告」、「決定ログに書くこと」である。完了条件は本文に写さず、completion の Manifest を正とする。
- イの観点を capability に分けるのは、3 つの段階が使うためである。アとウの観点は 1 つの段階だけが使うので、procedure の中に書く。
- 既存の procedure の schema は `trigger` を必須にする。`trigger.command` は段階の id と同じにする。
- 部品を足した後、`tt prompt update --target <target>` をタグの指定なし（`baseline`）で流しても、`.cursor/` などの出力は変わらない。部品は Kanban のジョブがタグを指定して取り込む。取り込み方（`baseline` が暗黙に足されるかを含む）は確かめていない（`backlog:07d507dc-651b-41f8-a781-99abde97d2cf`）。

### 3. completion の Manifest

仮に、`.kotoshiro/kanban/completion_manifests.yaml` に置く。段階の id を key にする。

```yaml
version: 1
stages:
  rc-intake:
    requires: []
    viewpoints: [requirement-what, requirement-why, u1]
    required_fields: [purpose, problem, business_requirements, target_screens, change_summary, kpi_name]
    human_agreement: never
    outputs: [check-report]
  rc-target-fit:
    requires: [rc-intake]
    viewpoints: [a1, a2, a3]
    required_fields: [confirmed_target_screens]
    human_agreement: always
    outputs: [check-report]
  rc-kpi:
    requires: [rc-target-fit]
    viewpoints: [u2, u3, u4, a4]
    required_fields: [kpi_baseline, kpi_target, measurement_method, measurement_period]
    human_agreement: always
    outputs: [check-report]
  rc-perf:
    requires: [rc-target-fit]
    viewpoints: [i1, i2, i3, i4]
    required_fields: []
    human_agreement: on-concern
    outputs: [check-report]
  rc-ui-impl:
    requires: [rc-kpi, rc-perf]
    viewpoints: [i1, i2]
    required_fields: []
    human_agreement: never
    outputs: [source-change-proposal, prototype-screens]
  rc-ui-review:
    requires: [rc-ui-impl]
    viewpoints: [i1, i2]
    required_fields: []
    human_agreement: always
    outputs: [source-change-proposal, prototype-screens]
  rc-summary:
    requires: [rc-ui-review]
    viewpoints: []
    required_fields: []
    human_agreement: never
    outputs: [summary, handover-notes]
```

- レーンと段階の対応は、ここに書かない。`lane_templates.yaml` の `acsTags` が正である。同じ対応を 2 か所に書くと、片方だけが直されてずれるためである。
- 統合版では、1 つのレーンの `acsTags` に `rc-intake`・`rc-target-fit`・`rc-kpi`・`rc-perf` を並べる。そのレーンの完了条件は、この 4 つの完了条件を合わせたものになり、Manifest は変えずに済む。
- Kanban に決まった書式があれば、それに合わせて書き換える。その場合も、段階を単位にすることと、条件の中身は変えない。

### 4. 決定ログ

仮に、カードのブランチの `docs/requirement-change/decision-log.yaml` に置く。カードごとにブランチが分かれるので、パスは固定にする。構造の概要は次のとおりである。

```yaml
version: 1
requirement:
  purpose: ""
  problem: ""
  business_requirements: []
  target_screens: []
  change_summary: ""
  kpi_name: ""
stages:
  rc-target-fit:
    status: done            # not-started | needs-human | done | stale
    viewpoints:
      a1: { result: ok, evidence: "", sources: [] }        # ok | concern | undeterminable
      a2: { result: undeterminable, evidence: "statistics not provided", sources: [] }
    proposals: []
    agreement: { decision: accepted, note: "", at: "" }    # accepted | changed | rejected
    runs:
      - { started_at: "", ended_at: "", trigger: first }   # first | upstream-change | human-edit
agreed:
  confirmed_target_screens: []
  kpi_baseline: ""
  kpi_target: ""
  measurement_method: ""
  measurement_period: ""
```

- YAML にするのは、completion の Manifest の完了条件を、項目の有無で機械的に確かめられるようにするためである。ヒトへの報告は、部品がこの内容から文章にして返す。
- R11 の 3 つの値は、`agreement.decision`、`runs[].trigger`、`runs[]` の時刻と `agreement.at` から数える。Kanban がカードの移動の履歴を残すなら、待ち時間はそちらから取る（`backlog:e5768111-2ed4-4e68-8b2a-4b3cadee1d24`）。

### 5. 検査スクリプト

既存の `form_app` の検査と同じ作りにする。

| ファイル | 役割 |
| :--- | :--- |
| `scripts/process/check_requirement_change_lanes.sh` | 入口。`--repo-root DIR` で対象のリポジトリを替えられる。`tt prompt tags` を呼び、Python の検査を呼ぶ |
| `scripts/process/lib/requirement_change_lanes_check.py` | `lane_templates.yaml`、completion の Manifest、部品の frontmatter と本文を PyYAML で読み、決まりを確かめる |
| `scripts/process/test/check_requirement_change_lanes_test.sh` | 自己試験。一時的なディレクトリに定義を写して壊し、検査が失敗することを確かめる |

確かめる決まりは次のとおりである。違反ごとに `rc_lanes_check_failed rule=<決まり> file=<ファイル> detail=<内容>` を 1 行出す。最後の行は `rc_lanes_check_ok` か `rc_lanes_check_failed count=<件数>` にする。

| rule | 確かめること | 要件 |
| :--- | :--- | :--- |
| `template-lanes` | `requirement-change` があり、7 つのレーンが R1 の順と title で並ぶ。最初のレーンだけがカードを作れる | R1 |
| `general-task-unchanged` | `general-task` の 6 つのレーンの title と順が変わっていない | R1 |
| `lane-stage` | 各レーンの `acsTags` が、completion の Manifest にある段階の id である。どの段階も、ちょうど 1 つのレーンに割り当てられている | R1、R10-5 |
| `stage-order` | レーンの並びが段階の前提に反しない。ある段階の前提の段階は、同じレーンか、それより前のレーンにある | R3 |
| `stage-requires` | Manifest の `requires` が R3 の表と同じで、循環が無い | R3、R10-6 |
| `part-exists` | 段階ごとに、id とタグが段階の id と同じ procedure が 1 つある。`rc-common` と `rc-perf-viewpoints` があり、R4 のタグを持つ | R4 |
| `part-tags` | 部品に `baseline` のタグが無い。`tt prompt tags` が 7 つのタグを出し、`baseline` に `rc-` で始まる部品が無い | R4-3 |
| `part-sections` | procedure が 5 つの見出しを持つ | R4 |
| `viewpoint-coverage` | Manifest の `viewpoints` が R2 の表と同じである。12 の観点がどれも 1 つ以上の段階にある。各観点の id が、その段階の procedure か `rc-perf-viewpoints` の本文にある | R2、R5 |
| `manifest-fields` | Manifest の各段階が 5 つの項目を持ち、`human_agreement` が 3 つの値のどれかで、R5 の割り当てと同じである | R5 |
| `lane-independent` | 部品の本文に「レーン」と `lane` の語が無い | R10-2 |

`scripts/process/build.sh` の `main` で、`check_form_app_android` の後に、この検査と自己試験を呼ぶ関数を足す。失敗したら `FAILED=true` にする。

### 未確認の点

| 点 | 仮の扱い | backlog |
| :--- | :--- | :--- |
| `acsTags` の書式。1 つのレーンに複数のタグを付けられるか。`baseline` が暗黙に足されるか | YAML の配列で書く | `backlog:07d507dc-651b-41f8-a781-99abde97d2cf` |
| completion の Manifest の書式と置き場所 | `.kotoshiro/kanban/completion_manifests.yaml` に段階を key にして置く | `backlog:ba1e726b-016a-4f87-846b-8b41b4e86ba9` |
| 1 つのレーンの中でのヒトとのやり取り、カードの差し戻し、移動の履歴 | やり取りと差し戻しはできる前提で書く。できない場合に備えて、部品をやり直せる作りにする | `backlog:e5768111-2ed4-4e68-8b2a-4b3cadee1d24` |
| レーンをまたぐ決定ログの引き継ぎ | カードのブランチの固定のパスに置き、部品が `git add` まで行う | `backlog:d682d911-713f-4d24-83db-472c839c2558` |
| 参照元が PoC で用意されるか | 無い観点は「判定不能」と報告する | `backlog:17915259-ac4b-4f50-91a4-a374dee5b7f6` |
| レーン数（7 か 6 か） | 7 とする | `backlog:dd994b8f-78b6-4282-82a2-76bf8d3a2316` |

上の 4 つ（`acsTags`、completion の Manifest、レーンとカードの動作、決定ログの引き継ぎ）は Kanban 側の仕様である。実装計画を作る前に確かめる。

## 検証シナリオ (Verification Scenarios)

顧客の資料の例（CVR 向上のためのボタン位置の変更）を使う。

1. `scripts/process/build.sh` を流す。要件変更レーンの検査が `rc_lanes_check_ok` を出し、自己試験も通り、`build.sh` が成功で終わる。
2. 自己試験の中で、定義を一時的なディレクトリに写して壊し、検査がそれぞれ失敗することを確かめる。
   1. `requirement-change` のレーンを 1 つ消すと、`rule=template-lanes` で失敗する。
   2. `UI実装` を `KPIと測定の確定` より前に動かすと、`rule=stage-order` で失敗する。
   3. レーンの `acsTags` を Manifest に無い id にすると、`rule=lane-stage` で失敗する。
   4. `procedures/rc-kpi.md` を消すと、`rule=part-exists` で失敗する。
   5. 部品のタグに `baseline` を足すと、`rule=part-tags` で失敗する。
   6. Manifest の `rc-target-fit` の `viewpoints` から `a3` を消すと、`rule=viewpoint-coverage` で失敗する。
   7. Manifest の `rc-kpi` の `human_agreement` を `never` にすると、`rule=manifest-fields` で失敗する。
   8. Manifest の `rc-intake` の `requires` に `rc-summary` を足すと、`rule=stage-requires` で失敗する。
   9. 部品の本文に「次のレーンへ進める」と書くと、`rule=lane-independent` で失敗する。
   10. `general-task` のレーンを 1 つ消すと、`rule=general-task-unchanged` で失敗する。
3. `tt prompt update --target cursor`、`--target codex`、`--target antigravity` を、タグを指定せずに流す。`.cursor/`・`.codex/`・`.agent/` に差分が出ない。
4. （以下はユーザーが行う受け入れ。未確認の点が決着した後に行う）Kanban で `requirement-change` のテンプレートからボードを作る。7 つのレーンが R1 の順に並ぶ。
5. 「要件登録」でカードを作り、「CVR を上げるため、申込画面のボタンの位置を変えたい」と入力する。AI は、目的、対象の画面、改修の内容を抽出し、解決したい課題と KPI の定義が足りないことを指摘する。ヒトが補うと、段階が完了になる。
6. カードを「目的と改修対象の照合」へ進める。
   - 参照元がある場合: AI は、申込画面の流入が少なく、離脱が手前の画面に集中していることを示し（`a2`・`a3` が「懸念あり」）、手前の画面の改修を提案する。ヒトが対象の画面を手前の画面に変えて合意すると、段階が完了になり、合意が「変えた」と記録される。
   - 参照元が無い場合: AI は `a2`・`a3` を「判定不能」と報告し、足りない参照元を挙げる。数値は出さない。
7. カードを「KPIと測定の確定」へ進める。AI は現状値、目標値、測定方法、期間を提案する。ヒトが合意すると、合意した内容が決定ログに残る。
8. カードを「性能リスクの見積もり」へ進める。懸念が無ければ、ヒトの合意なしで段階が完了になる。懸念があれば、ヒトが進めるかを決める。
9. カードを「UI実装」へ進める。AI はソースコードの修正案とプロトタイプ画面案を出し、修正案に対する `i1`・`i2` の結果を報告する。
10. カードを「UIプロトタイプ確認」へ進める。ヒトが「隣の画面にも同じボタンを置きたい」と指示する。対象の画面が変わるので、AI は要件の構造化からやり直すことを提案する。カードを「要件登録」へ戻すと、`rc-target-fit` 以降の段階が「古い」になり、やり直しの履歴が残る。
11. やり直しの後、カードを「検討内容まとめ」まで進める。AI は、検討内容と方針、合意した KPI と測定方法、次工程への申し送りをまとめる。
12. 決定ログから、境目ごとの 3 つの値（ヒトが内容を変えた回数、後続のやり直しの回数、待ち時間）を数えられる。この例では、「目的と改修対象の照合」の後の境目で、ヒトが内容を変えた回数が 1 になる。

## テスト項目 (Testing for the Requirements)

| 要件 | 確かめ方（自動） |
| :--- | :--- |
| R1 | `template-lanes`、`general-task-unchanged`、`lane-stage`（シナリオ 2-1、2-3、2-10） |
| R2 | `viewpoint-coverage`（シナリオ 2-6） |
| R3 | `stage-order`、`stage-requires`（シナリオ 2-2、2-8） |
| R4 | `part-exists`、`part-tags`、`part-sections`（シナリオ 2-4、2-5）。出力が変わらないことはシナリオ 3 |
| R5 | `manifest-fields`、`viewpoint-coverage`（シナリオ 2-6、2-7） |
| R10 | `lane-independent`、`lane-stage`、`stage-requires`（シナリオ 2-9） |
| R12 | `scripts/process/test/check_requirement_change_lanes_test.sh` が通る |
| R6・R7・R8・R9・R11 | 部品の本文に書く決まりで、Kanban の上でしか動かせない。自動では、procedure が決まった見出しを持つこと（`part-sections`）までを確かめる。動作は、シナリオ 4〜12 の受け入れで確かめる |

R6〜R9 と R11 を自動で確かめるには、Kanban のジョブを手元で動かす手段が要る。その手段が分かった時点で、試験を足す。

### ビルド・全体検証

1. ビルドと検査（Go の手順は対象が無いので何もしない。`form_app` の検査と、要件変更レーンの検査と自己試験が流れる）:

   ```bash
   scripts/process/build.sh
   ```

2. 検査だけを流す:

   ```bash
   scripts/process/check_requirement_change_lanes.sh
   scripts/process/test/check_requirement_change_lanes_test.sh
   ```

3. 出力が変わらないことを確かめる:

   ```bash
   tt prompt update --target cursor
   tt prompt update --target codex
   tt prompt update --target antigravity
   git status --short .cursor .codex .agent
   ```

4. 統合試験は本変更では流さない。`scripts/process/integration_test.sh` は `tests/go.mod` が無いと何も流さず、カテゴリの指定（`--categories`）にも対応していないためである。Kanban の上での確かめは、シナリオ 4〜12 の受け入れで行う。
