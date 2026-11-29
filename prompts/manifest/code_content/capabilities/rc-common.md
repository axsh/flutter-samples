---
apiVersion: agent.meta/v1
kind: capability
id: rc-common
uid: f3480c6a-43e2-4a0f-a5a8-3c597df23815
title: "要件変更の共通の決まり"
description: >-
  決定ログの読み書き、観点の結果、前提の確かめ、やり直し、コミットの決まり。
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

段階の作業で共通して守る。段階ごとの手順は各段階の capability を読む。

## 決定ログ

- パスは作業ツリーの `prompts/requirement-change/decision-log.yaml` に固定する。無ければ初回に作る。
- カードの id は `tmp/cardbot/card-description.md` の frontmatter の `cardId` から読み、`card_id` に書く。読めなければ空のままヒトに報告する。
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

- 観点の結果は `ok`（問題なし）・`concern`（懸念あり）・`undeterminable`（判定不能）だけを使う。
- 参照元の場所は設定から受け取る。本文に顧客データの場所や中身を書かない。
- 参照元が無い・設定に無いときは `undeterminable` とし、足りない参照元を `evidence` に書く。数値や遷移を推測で作らない。
- `concern` と `undeterminable` はヒトへの報告に必ず含める。

## 前提とやり直し

- ジョブの開始時に決定ログを読む。この段階の前提の段階がすべて `status: done` でなければ作業しない。足りない段階の id をヒトに報告して終わる。`stale` は完了と扱わない。
- ある段階の結果を変えたら、その段階を前提にする後続（直接・間接）の `status` をすべて `stale` にする。
- 同じ段階を再実行するときは、既存の結果を消さず、`runs` に 1 行足す。`trigger` は初回 `first`、前提の変化によるやり直し `upstream-change`、ヒトの修正によるやり直し `human-edit`。
- ヒトの合意が要るのに未記録なら `status: needs-human` にして終わり、次のジョブで合意を記録して続ける。

## コミット

- 決定ログを書くたびに、`git add prompts/requirement-change/decision-log.yaml` を行い、ステージされたことを確かめる。ステージされていなければヒトに報告して終わる。その後 `git commit` と `git push` を行う。代わりのコミットには頼らない。

## 統合の判断材料

- 決定ログから、ヒトが内容を変えた回数（`agreement.decision` が `changed` または `rejected`）、後続のやり直しの回数（`runs[].trigger` が `upstream-change`）、待ち時間（ヒト待ちから `agreement.at` まで）、ジョブの回数（`runs` の件数）を数えられる形を崩さない。
