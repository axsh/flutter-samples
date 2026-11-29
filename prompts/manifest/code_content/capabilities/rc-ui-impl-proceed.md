---
apiVersion: agent.meta/v1
kind: capability
id: rc-ui-impl-proceed
uid: 8e3138c9-8ddb-4128-b3fa-5f3fbd475ed0
title: "進めてよい条件: UI実装"
description: >-
  段階 rc-ui-impl を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-ui-impl
---
# 進めてよい条件: UI実装

## 前提の段階

- `rc-kpi`
- `rc-perf`

## 観点

- `i1`
- `i2`

## 必須の項目

なし

## ヒトの合意

- `never`

## 成果物

- `source-change-proposal`
- `prototype-screens`

## 判定の手順

1. 決定ログの前提の段階が、どれも完了で、古くないことを確かめる。
2. 観点のそれぞれに結果があることを確かめる。結果の中身は評価し直さない。
3. 必須の項目が埋まっていることを確かめる。
4. ヒトの合意が要る場合（`always`、または `on-concern` かつ concern の観点あり）、合意と時刻が記録されていることを確かめる。
5. 成果物があることを確かめる。
6. すべて揃っていれば complete とする。「判定不能」や「懸念あり」の観点は、欠けではなく注記として挙げる。
7. 1 つでも欠けていれば incomplete とし、欠けている点を挙げる。

