# 要件の聞き取り 確認レポート（第1回）

- カード: test004 (`d2429548-a754-4606-8f98-7b5d15adca18`)
- 実施: 2026-12-01T00:46:05Z / trigger: first

## 入力材料

| 材料 | 内容 |
| :--- | :--- |
| カード Title | `test004` |
| カード Description | 未設定 |
| 担当者コメント | `@cardbot こんにちは`（あいさつのみ） |
| 決定ログ | 本回で新規作成（既存なし） |

## 観点の結果

| 観点 | 結果 | 根拠 |
| :--- | :--- | :--- |
| `requirement-what` | `undeterminable` | `target_screens` と `change_summary` が未取得。どの画面をどう変えるかの手がかりがカード・コメントのいずれにも無い。 |
| `requirement-why` | `undeterminable` | `purpose` と `problem` が未取得。改修の動機を示す記述が無い。 |
| `u1` | `undeterminable` | `purpose` が未確定のため、対応する KPI を1つに特定できない。現状値の取得は本段階の範囲外。 |

## 対象アプリの画面一覧（候補の根拠）

`.kotoshiro/kanban/agent-vm/image.yaml` の `integrations.android_viewer.flutter_app_dir: form_app` より、対象は `form_app`。
`form_app/lib/main.dart` の `demos` 定義および各画面の `AppBar` タイトルから抽出。

| 画面に出ている名前 | route | ソース |
| :--- | :--- | :--- |
| Form Samples（一覧・入口） | `/` | `lib/main.dart` `HomePage` |
| Sign in Form（demo 名: Sign in with HTTP） | `/signin_http` | `lib/src/sign_in_http.dart:41` |
| Autofill | `/autofill` | `lib/src/autofill.dart:22` |
| Form widgets | `/form_widgets` | `lib/src/form_widgets.dart:27` |
| 📖 Story Generator（demo 名: Validation） | `/validation` | `lib/src/validation.dart:25` |

## 本回の質問

1. `purpose` — 改修でどうなったらうれしいか（例を添付）
2. `problem` — いまお困りのこと（数値不要と明示）
3. `target_screens` — 変えたい画面（上表の画面名を候補として提示）

`business_requirements` / `change_summary` / `kpi_name` は、1問あたり3問までの制約により次回以降へ送る。
`change_summary` は `target_screens` 確定後に具体案を出せるため、順序上も後送が適切。

## 次回への申し送り

- 担当者の回答を受けたら、Cardbot の言葉で言い直して確認する。
- `purpose` が手段（例「ボタンを大きくしたい」）で返ってきた場合は、その先の目的を尋ね直す。
- 画面が特定できたら、`change_summary` の案を2〜3個、利点と注意点付きで提示する。
- 提示した案は `proposals` に `status: proposed` で記録し、了承を得たものだけ `accepted` にして `requirement` に書く。
