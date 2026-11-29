# 確認結果のまとめ: 要件の聞き取りと整理

- カード: test002 (b87eddc8-2549-43d8-83fd-9c80cf338a29)
- 実施: 2026-11-29T18:10:55+00:00 / 1 回目 (trigger: first)

## 観点ごとの結果

| 観点 | 結果 | 根拠 |
| :--- | :--- | :--- |
| requirement-what | undeterminable | カード本文が未設定でタイトル "test002" のみ。担当者のお返事もまだ無く、対象画面・変更内容を示す材料が無い。 |
| requirement-why | undeterminable | 改修の目的、および現場で起きている困りごとに相当する記述が、カード・コメントのいずれにも無い。 |
| u1 | undeterminable | 目的が未確定のため、指標を 1 つに絞れているかを評価できない。目的を伺った後に候補を提示する。 |

いずれも「材料が無いため判断できない」であり、懸念 (concern) を検出したものではない。

## 要件 6 項目の状態

すべて未取得。担当者の言葉または受け入れられた案のみで埋める方針のため、推測による記入は行っていない。

## 対象アプリの画面一覧（調査結果）

`.kotoshiro/kanban/agent-vm/image.yaml` の `integrations.android_viewer.flutter_app_dir` が `form_app` を指すため、
`form_app/lib/main.dart` の `demos` 定義および各画面の `AppBar` タイトルから、画面の一覧を読み取った。

| 一覧での名前 | 開いた後の名前 | ソース | 主な入力項目・内容 |
| :--- | :--- | :--- | :--- |
| （一覧そのもの） | Form Samples | `lib/main.dart` (`HomePage`) | 一覧画面。下記 4 画面への入口。 |
| Sign in with HTTP | Sign in Form | `lib/src/sign_in_http.dart` | Email、Password。送信して結果ダイアログを表示。 |
| Autofill | Autofill | `lib/src/autofill.dart` | First Name ほか、自動入力候補に対応した入力欄。 |
| Form widgets | Form widgets | `lib/src/form_widgets.dart` | Description（自由記述）、Date、Estimated value（スライダー）、チェックボックス、スイッチ。 |
| Validation | 📖 Story Generator | `lib/src/validation.dart` | Enter an adjective、Enter a noun、同意チェック。Submit 時に入力検証。 |

注意: 一覧 (`demos` の `name`) と、各画面の `AppBar` タイトルが 2 画面で食い違う
（Sign in with HTTP → Sign in Form、Validation → 📖 Story Generator）。担当者が画面を指す際に
混乱しうるため、担当者への提示では両方の名前を併記した。この食い違い自体は改修対象ではなく、
担当者が「どの画面か」を取り違えないための配慮である。

この一覧は、担当者へ「変えたい画面」の候補として提示した。担当者が選んだ画面のみを
`requirement.target_screens` に記録する。

## 今回の質問

1. 改修の目的（どうなったらうれしいか）
2. いまお困りのこと
3. 変えたい画面（上記の候補を添付）

「守りたい条件・ご要望」「変えたい内容」「成果を測る指標」は、上記のお返事を受けてから、
具体的な案を添えて次回に伺う。

## 次回に引き継ぐこと

- 目的が手段（例: ボタンを大きくしたい）の形で返ってきた場合は、その先の目的を尋ね直す。
- 画面が決まったら、その画面に対して考えられる変え方を 2〜3 個、利点と注意点を添えて提示する。
- 指標は、目的が決まった後に候補を出し、1 つに絞ることを薦める。現状値の取得はこの段階では行わない。
