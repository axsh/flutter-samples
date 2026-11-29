---
apiVersion: agent.meta/v1
kind: capability
id: rc-perf
uid: 7e79faad-8d20-435f-ad76-f3ed96fdc892
title: "性能リスクの見積もり"
description: >-
  確定した改修対象について性能の懸念を見積もる。
body: inline
tags:
  - rc-perf
uses_capabilities:
  - rc-common
  - rc-perf-viewpoints
---
# 性能リスクの見積もり

{{capability:rc-common}}

{{capability:rc-perf-viewpoints}}

## 前提

- `rc-target-fit` が `done` であること。

## すること

1. 確定した改修対象について、性能観点の見積もり手順で `i1` から `i4` を評価する。
2. 懸念（`concern`）が 1 つでもあれば、ヒトが進めるかを決めるまで `needs-human` にする。
3. 懸念が無ければ、ヒトの合意なしで `done` にしてよい。

## 観点

- `i1`（見積もり）
- `i2`（見積もり）
- `i3`（見積もり）
- `i4`（見積もり）

定義は `rc-perf-viewpoints` を読む。

## ヒトへの報告

- 4 観点の結果を返す。懸念があるときは進めるかの判断を求める。

## 決定ログに書くこと

- viewpoints `i1` から `i4`、必要なら agreement、runs。
