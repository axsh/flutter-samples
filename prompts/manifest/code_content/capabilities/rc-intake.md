---
apiVersion: agent.meta/v1
kind: capability
id: rc-intake
uid: 94d5e6a2-6766-4856-af9c-390fa68d97f8
title: "要件の構造化"
description: >-
  ビジネス要件から目的・課題・画面・改修・KPI を抽出し、欠けを指摘する。
body: inline
tags:
  - rc-intake
uses_capabilities:
  - rc-common
---
# 要件の構造化

{{capability:rc-common}}

## 前提

- なし。決定ログが無ければ新規に作る。

## すること

1. ヒトが書いたビジネス要件から、目的、解決したい課題、対象の画面、改修の内容、KPI の名前を抽出する。
2. 欠けや曖昧さを指摘し、ヒトの追加入力があれば反映する。
3. 観点の結果を付ける。

## 観点

- `requirement-what`: どの画面にどんな改修かが具体的か。
- `requirement-why`: なぜ必要かが書かれているか。
- `u1`: 目的に対応する KPI が 1 つに定まっているか。定まっていなければ指摘する。現状値の取得はこの段階ではしない。

## ヒトへの報告

- 抽出結果、欠け、観点の結果を返す。

## 決定ログに書くこと

- `requirement` の各項目、観点 `requirement-what`・`requirement-why`・`u1` の結果、`runs` への追記。
- 必須が揃い観点の結果が付いたら `status: done`。欠けがあれば `needs-human`。
