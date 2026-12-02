---
apiVersion: agent.meta/v1
kind: capability
id: rc-ui-review-proceed
uid: 61a4151e-dcbc-4ada-9a43-f99406d67a7a
title: "進めてよい条件: UIプロトタイプ確認"
description: >-
  段階 rc-ui-review を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-ui-review
---
# 進めてよい条件: UIプロトタイプ確認

## 決定ログの見方

- 場所: `prompts/requirement-change/decision-log.yaml`（作業ツリーにあるもの。カードのブランチの先頭を読む）。
- 読む項目:
  - `stages.<段階の id>.status`: この段階の状態（`needs-human`、`done`、`stale`）。
  - `stages.<段階の id>.viewpoints.<観点の id>.result`: 観点の結果（`ok`、`concern`、`undeterminable`）。
  - `stages.<段階の id>.agreement`: 担当者の合意（`decision` と `at`）。
  - `stages.<段階の id>.artifacts`: 成果物のパス。
  - `requirement`: 要件の項目。`agreed` に、決まった画面、KPI の数値、測り方、測る期間がある。
- 段階の id は、この capability の `tags` に書いてある段階である。

## 前提の段階

- `rc-ui-impl`

## 観点

- `i1` 呼び出し回数の増加: 改修で API 呼び出し数や取得データ量が増え、表示が遅くならないか。
- `i2` 画像・データ量: 追加する画像や表示件数が、画面の読み込み時間を延ばさないか。

## 必須の項目

なし

## 担当者の合意

- `always`

## 成果物

- `source-change-proposal`
- `prototype-screens`

## 判定の手順

1. 決定ログの前提の段階が、どれも完了で、古くないことを確かめる。
2. 観点のそれぞれに結果があることを確かめる。結果の中身は評価し直さない。
2a. 観点について「結果がある」とは、決定ログにその観点のエントリがあり、`result` が `ok`・`concern`・`undeterminable` のいずれかであること。`undeterminable`（判定不能）と `concern`（懸念あり）は欠けに数えず、注記にする。
5a. 成果物について「ある」とは、決定ログの `artifacts` にパスがあり、そのパスのファイルが作業ツリーに存在すること。パスだけの記載は足りない。
3. 必須の項目が埋まっていることを確かめる。
4. 担当者の合意が要る場合（`always`、または `on-concern` かつ concern の観点あり）、合意と時刻が記録されていることを確かめる。
5. 成果物があることを確かめる。
6. すべて揃っていれば complete とする。「判定不能」（`undeterminable`）や「懸念あり」（`concern`）の観点は、欠けではなく注記として挙げる。
7. 1 つでも欠けていれば incomplete とし、欠けている点を挙げる。

## 結果の書き方

結果の文章（`reason_ja` と `missing_items`）は、要件定義の担当者がそのまま読む。次に従って書く。判定の条件は、上の「判定の手順」のまま変えない。

- 丁寧語（です・ます）で書く。相手を三人称の呼び名で指さない。責める言い方（「欠け」「未記載」「不足」）をしない。
- 項目 id、観点 id、段階の id、状態の値、ファイルのパス、仕組みの言葉を書かない。
- `reason_ja` は、いまの状態と、次にできることを 1〜2 文で書く。
  - 進められるとき: 「試作画面のご確認がそろいました。次の工程へ進められます。」
  - まだのとき: 「まだ次の工程へは進められません。Cardbot とのやり取りを続けると、残りの点を一緒に決められます。」
- 確かめた結果が「手元の情報では判断できません」「気になる点があります」となったものは、進められない理由にせず、注記として添える。
- `missing_items` は、これから決めたい点を、次の書き方で 1 件ずつ書く。

| 揃っていないもの | 書き方 |
| :--- | :--- |
| 前提の段階 | 前の工程での確認 |
| 観点の結果 | Cardbot による確認 |
| 担当者の合意 | この内容で進めてよいかのお返事 |
| 成果物 `source-change-proposal` | 変更の案 |
| 成果物 `prototype-screens` | 試作画面 |
