---
apiVersion: agent.meta/v1
kind: capability
id: rc-target-fit
uid: d6804e07-8a3c-48fa-b52f-c7f19577692c
title: "目的と改修対象の照合"
description: >-
  目的の指標と改修対象の画面を、画面遷移と統計データに照らす。
body: inline
tags:
  - rc-target-fit
uses_capabilities:
  - rc-common
---
# 目的と改修対象の照合

{{capability:rc-common}}

## 前提

- `rc-intake` が `done` であること。

## すること

1. 目的の指標と改修対象の画面を、画面遷移の知識と統計データに照らす。
2. 対象の画面を変えるべきなら代案を `proposals` に出す。
3. ヒトの合意を `agreement` に記録し、受け入れた画面を `agreed.confirmed_target_screens` と `requirement.target_screens` に反映する。
4. 対象が変わったら、この段階を前提にする後続を `stale` にする。

## 観点

- `a1` 目的と対象画面の整合: 目的の指標を、改修する画面・要素で実際に動かせるか。
- `a2` 改修画面の流入量: 改修画面に入るユーザ数が少なく、効果が出にくくないか。
- `a3` 離脱ポイントの位置: 離脱が最も多い画面より深い階層だけを直そうとしているなら、手前の離脱が多い画面の改修を提案する。

## ヒトへの報告

- 3 観点の結果、代案、合意の要請を返す。

## 決定ログに書くこと

- viewpoints `a1`・`a2`・`a3`、proposals、agreement、confirmed_target_screens、runs。
- 合意が無ければ `needs-human`。
