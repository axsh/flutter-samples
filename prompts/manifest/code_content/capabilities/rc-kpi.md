---
apiVersion: agent.meta/v1
kind: capability
id: rc-kpi
uid: 8e1ad0d4-4ad6-424a-b1d6-02e3544b46f1
title: "KPIと測定の確定"
description: >-
  KPI の現状値と目標・測定方法・期間を提案し、合意を記録する。
body: inline
tags:
  - rc-kpi
uses_capabilities:
  - rc-common
---
# KPIと測定の確定

{{capability:rc-common}}

## 前提

- `rc-target-fit` が `done` であること。

## すること

1. KPI の現状値と過去の推移を参照元から取得する。無ければ判定不能とする。
2. 目標値、測定方法、測定の期間を提案する。
3. ヒトの合意後に `agreed` の KPI 項目へ書く。

## 観点

- `u2` 現状値の把握: 改修前の KPI の値を示せるか。
- `u3` 目標状態の妥当性: 目標値が達成可能な水準か。
- `u4` 測定方法と期間: どのデータでいつからいつまで測るかが決まり、取得できる状態か。
- `a4` 効果の測定可能性: 基準値と測定方法があり、目的への効果を後から検証できるか（`u2` と `u4` と同確認のため、この段階で 1 回だけ行う）。

## ヒトへの報告

- 観点の結果、提案、合意の要請を返す。

## 決定ログに書くこと

- viewpoints、proposals、agreement、`agreed` の `kpi_baseline`・`kpi_target`・`measurement_method`・`measurement_period`、runs。
- 合意が無ければ `needs-human`。
