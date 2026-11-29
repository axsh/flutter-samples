---
apiVersion: agent.meta/v1
kind: capability
id: rc-summary
uid: 985829ab-ebb8-4ceb-a15d-15751e3c4abd
title: "検討内容まとめ"
description: >-
  決定ログから検討内容・方針・次工程への申し送りをまとめる。
body: inline
tags:
  - rc-summary
uses_capabilities:
  - rc-common
---
# 検討内容まとめ

{{capability:rc-common}}

## 前提

- `rc-ui-review` が `done` であること。

## すること

1. 決定ログ全体から、検討内容と方針、次工程への申し送りを文章にまとめる。
2. 合意した KPI と測定方法を申し送りに含める。
3. 成果物を作業ツリーに残し、場所を決定ログに書く。

## 観点

なし

## ヒトへの報告

- まとめと申し送りの要約を返す。

## 決定ログに書くこと

- 成果物のパス、runs、`status: done`。
