---
apiVersion: agent.meta/v1
kind: capability
id: rc-ui-impl
uid: e4c4b677-1daf-4708-bb3f-754f1bcd22bc
title: "UI実装"
description: >-
  ソースの修正案とプロトタイプを作り、i1 と i2 を確かめ直す。
body: inline
tags:
  - rc-ui-impl
uses_capabilities:
  - rc-common
  - rc-perf-viewpoints
---
# UI実装

{{capability:rc-common}}

{{capability:rc-perf-viewpoints}}

## 前提

- `rc-kpi` と `rc-perf` が両方 `done` であること。

## すること

1. ソースコードの修正案とプロトタイプ画面案を作り、作業ツリーに残す。場所は決定ログに記録する。
2. 修正案に対して `i1` と `i2` を確かめ直す。

## 観点

- `i1`（確かめ直し）
- `i2`（確かめ直し）

## ヒトへの報告

- 修正案とプロトタイプの要約、`i1`・`i2` の結果を返す。

## 決定ログに書くこと

- 成果物の場所と要約、viewpoints、runs。`status: done`（ヒトの合意は不要）。
