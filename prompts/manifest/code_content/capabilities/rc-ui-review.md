---
apiVersion: agent.meta/v1
kind: capability
id: rc-ui-review
uid: 8d64b10d-406b-44e7-8f8b-62380fe3ee45
title: "UIプロトタイプ確認"
description: >-
  ヒトの追加指示を反映し、必要なら要件の構造化からやり直すことを提案する。
body: inline
tags:
  - rc-ui-review
uses_capabilities:
  - rc-common
  - rc-perf-viewpoints
---
# UIプロトタイプ確認

{{capability:rc-common}}

{{capability:rc-perf-viewpoints}}

## 前提

- `rc-ui-impl` が `done` であること。

## すること

1. ヒトの追加の指示を修正案へ反映し、`i1` と `i2` を確かめ直す。
2. 指示が目的、対象の画面、KPI のどれかを変えるなら、`rc-intake` からやり直すよう提案する。この段階では要件を書き換えない。ヒトはカードを要件登録の作業へ戻す。
3. 見た目の調整など要件を変えない指示は、この段階の中で修正案を直す。
4. ヒトの確認の合意を記録する。

## 観点

- `i1`（確かめ直し）
- `i2`（確かめ直し）

## ヒトへの報告

- 反映結果、観点の結果、やり直しの提案（必要なとき）、合意の要請を返す。

## 決定ログに書くこと

- 更新した成果物、viewpoints、agreement、runs。合意が無ければ `needs-human`。
