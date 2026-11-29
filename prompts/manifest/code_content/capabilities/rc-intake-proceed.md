---
apiVersion: agent.meta/v1
kind: capability
id: rc-intake-proceed
uid: 9cd21049-2d36-4b50-bb55-3f1c423d58e2
title: "進めてよい条件: 要件の構造化"
description: >-
  段階 rc-intake を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-intake
---
# 進めてよい条件: 要件の構造化

## 前提の段階

なし

## 観点

- `requirement-what`
- `requirement-why`
- `u1`

## 必須の項目

- `purpose`
- `problem`
- `business_requirements`
- `target_screens`
- `change_summary`
- `kpi_name`

## ヒトの合意

- `never`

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

