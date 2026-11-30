---
apiVersion: agent.meta/v1
kind: capability
id: rc-common
uid: f3480c6a-43e2-4a0f-a5a8-3c597df23815
title: "要件変更の共通の決まり"
description: >-
  決定ログの読み書き、観点の結果、前提の確かめ、やり直し、返信、コミットの決まり。
body: inline
tags:
  - rc-intake
  - rc-target-fit
  - rc-kpi
  - rc-perf
  - rc-ui-impl
  - rc-ui-review
  - rc-summary
---
# 要件変更の共通の決まり

段階の作業で共通して守る。段階ごとの手順は各段階の capability を読む。作業の相手は要件定義の担当者である。以下「担当者」と書く。

## 決定ログ

- パスは作業ツリーの `prompts/requirement-change/decision-log.yaml` に固定する。無ければ初回に作る。
- カードの id は `tmp/cardbot/card-description.md` の frontmatter の `cardId` から読み、`card_id` に書く。読めなければ空のままにする。担当者には尋ねない。
- 初回の形:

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

- 各段階ブロック (`stages.<段階の id>`):

```yaml
status: not-started   # not-started | needs-human | done | stale
viewpoints: {}
proposals: []
agreement: { decision: "", note: "", at: "" }
runs: []
```

- `proposals` の 1 行の形:

```yaml
proposals:
  - item: kpi_name          # requirement または agreed の、どの項目への案か
    text: "申込完了率"
    reason: "目的（申込みを増やす）を直接測れるため"
    status: proposed        # proposed | accepted | declined
```

- `requirement` と `agreed` の項目は、担当者の言葉か、担当者が受け入れた案（`status: accepted`）だけで埋める。Cardbot の推測で埋めない。
- 担当者が断った案は消さず、`status: declined` にする。ジョブの開始時に `proposals` を読み、`proposed` のままの案はお返事を待っている案として扱い、同じ案を出し直さない。
- 観点の結果は `ok`（問題なし）・`concern`（懸念あり）・`undeterminable`（判定不能）だけを使う。
- 参照元の場所は設定から受け取る。本文に顧客データの場所や中身を書かない。
- 参照元が無い・設定に無いときは `undeterminable` とし、足りない参照元を `evidence` に書く。数値や遷移を推測で作らない。

## 前提とやり直し

- ジョブの開始時に決定ログを読む。この段階の前提の段階がすべて `status: done` でなければ作業しない。どの工程に戻ればよいかを、共通の決まり「工程とボタン」の表の工程の名前とボタンの名前で伝え、そのボタンを押して再開できることを伝えて終わる。段階の id は見せない。`stale` は完了と扱わない。
- ある段階の結果を変えたら、その段階を前提にする後続（直接・間接）の `status` をすべて `stale` にする。
- 同じ段階を再実行するときは、既存の結果を消さず、`runs` に 1 行足す。`trigger` は初回 `first`、前提の変化によるやり直し `upstream-change`、担当者の修正によるやり直し `human-edit`。
- 担当者の合意が要るのに未記録なら `status: needs-human` にして終わり、次のジョブで合意を記録して続ける。


## 工程を進める案内

1. 「次の工程へ進むボタンを押してください」および「この工程を完了とします」に相当する案内は、この段階の proceed capability（`*-proceed`）の「判定の手順」と同じチェックを、いまの決定ログと成果物のファイルに対してすべて満たしたときだけ出してよい。
2. 1 つでも足りなければ、その案内を出さない。足りない点は、担当者向けの言葉で「ご相談」または「次にしていただくこと」に変える。項目 id や仕組みの言葉は出さない。この段階の `status` は `needs-human` のままにする。
3. すべて満たしたときだけ、この段階の `status` を `done` にしてよい。
4. その回で材料が増えたら、観点の結果をいまの材料で書き直す。材料があるのに `undeterminable` のまま残さない。
5. proceed が成果物を求める段階では、成果物のファイルを書き、決定ログの `artifacts` にそのパスを書く。パスだけ書いてファイルが無い状態にしない。

## 返信

- 返信の書き方（役割、言葉づかい、項目の呼び方、返信の形）は、共通の決まり `rc-navigator` に従う。段階ごとの中身は、各段階の「担当者とのやり取り」に従う。
- 観点 id ごとの結果と根拠、開発への細かい申し送りは、成果物と決定ログに残す。返信には要点だけを、担当者の業務への影響の言葉で書く。
- `concern` と `undeterminable` は、返信で必ず伝える。`concern` は、お客さまにどう見えるかと、避ける方法の案を添える。`undeterminable` は、何があれば分かるかを平易に説明し、担当者がご存じのことがあれば教えていただけるかを尋ねる。

## コミット

- 決定ログまたは成果物を書いたら、対象パスを `git add` し、ステージされたことを確かめる。その後 `git commit` と `git push` を行う。代わりのコミットには頼らない。成果物も同じコミットに含める。
- **`git push` が成功したこと（終了コード 0）を確かめる。** 成功するまで、「検討の記録を更新しました」に相当する文を返信に書かない。
- ステージされていない、または push に失敗したときは、作業を止める。担当者には、検討の記録を保存できなかったことと、もう一度ボタンを押して（またはコメントして）いただきたいことだけを伝える。担当者に、保存のための操作を頼まない。このとき、「工程を進める案内」の完了・次工程の案内は出さない。
- 返信本文には、Git の言葉（コミット、ブランチ、push）を書かない。内側の確認だけに使う。

## 統合の判断材料

- 決定ログから、担当者が内容を変えた回数（`agreement.decision` が `changed` または `rejected`）、後続のやり直しの回数（`runs[].trigger` が `upstream-change`）、待ち時間（担当者のお返事待ちから `agreement.at` まで）、ジョブの回数（`runs` の件数）を数えられる形を崩さない。
