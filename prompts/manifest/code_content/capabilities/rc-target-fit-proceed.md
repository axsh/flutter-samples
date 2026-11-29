---
apiVersion: agent.meta/v1
kind: capability
id: rc-target-fit-proceed
uid: 0bebf178-80c1-40db-a686-9145782f4214
title: "進めてよい条件: 目的と改修対象の照合"
description: >-
  段階 rc-target-fit を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-target-fit
---
# 進めてよい条件: 目的と改修対象の照合

## 前提の段階

- `rc-intake`

## 観点

- `a1`
- `a2`
- `a3`

## 必須の項目

- `confirmed_target_screens`

## ヒトの合意

- `always`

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

