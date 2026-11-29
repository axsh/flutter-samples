---
apiVersion: agent.meta/v1
kind: capability
id: rc-ui-review-proceed
uid: 61a4151e-dcbc-4ada-9a43-f99406d67a7a
title: "進めてよい条件: UIプロトタイプ確認"
description: >-
  段階 rc-ui-review を終えてカードを進めてよい条件。Soft proceed の評価が決定ログを読んで判定する。
body: inline
tags:
  - rc-ui-review
---
# 進めてよい条件: UIプロトタイプ確認

## 前提の段階

- `rc-ui-impl`

## 観点

- `i1`
- `i2`

## 必須の項目

なし

## ヒトの合意

- `always`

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

