---
apiVersion: agent.meta/v1
kind: capability
id: rc-perf-proceed
uid: 381e3f28-c41b-4d51-8e26-d9f0fe93f83e
title: "進めてよい条件: 性能リスクの見積もり"
description: >-
  段階 rc-perf を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-perf
---
# 進めてよい条件: 性能リスクの見積もり

## 前提の段階

- `rc-target-fit`

## 観点

- `i1`
- `i2`
- `i3`
- `i4`

## 必須の項目

なし

## ヒトの合意

- `on-concern`

## 成果物

- `check-report`

## 判定の手順

1. 決定ログの前提の段階が、どれも完了で、古くないことを確かめる。
2. 観点のそれぞれに結果があることを確かめる。結果の中身は評価し直さない。
3. 必須の項目が埋まっていることを確かめる。
4. ヒトの合意が要る場合（`always`、または `on-concern` かつ concern の観点あり）、合意と時刻が記録されていることを確かめる。
5. 成果物があることを確かめる。
6. すべて揃っていれば complete とする。「判定不能」や「懸念あり」の観点は、欠けではなく注記として挙げる。
7. 1 つでも欠けていれば incomplete とし、欠けている点を挙げる。

