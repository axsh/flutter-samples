# 003-SoftProceed-Stage-Alignment

> **Source Specification**: `prompts/phases/000-foundation/branches/main/ideas/003-SoftProceed-Stage-Alignment.md`

## Goal Description

段階ジョブが Soft proceed と同じ完了条件を満たす前に「次の工程へ」と案内しないようにする。決定ログの push 成功確認、観点・check-report の完了時更新、proceed 判定の明確化、検査の追加を行う。

## User Review Required

None.

## Requirement Traceability

| Requirement (from Spec) | Implementation Point |
| :--- | :--- |
| R1 工程を進める案内のゲート | `rc-common.md`「工程を進める案内」。検査 `advance-gate` |
| R2 保存の確認（push 成功） | `rc-common.md`「コミット」。検査 `commit-verify` |
| R3 観点と check-report | `rc-common.md` と各段階 capability |
| R4 proceed 判定の明確化 | 7× `*-proceed.md`。検査 `proceed-sections` |
| R5 navigator | `rc-navigator.md`。検査 `navigator-policy` |
| R6 次にお願いすること | 7× 段階 capability。検査 `part-sections` |
| R7 検査 | `requirement_change_lanes_check.py`、自己試験 |
| O1 Complete Requirements | 実装しない |
| backlog 2c9460e5 / 5a487013 | 実装しない（受け入れ・運営） |

## Proposed Changes

### scripts/process

#### [MODIFY] `scripts/process/lib/requirement_change_lanes_check.py`

* **Logic**:
  * 定数: `ADVANCE_GATE_HEADING = "工程を進める案内"`、`COMMIT_HEADING = "コミット"`。
  * `check_advance_gate`: `rc-common` に見出しがあり、本文に「判定の手順」または proceed と同じチェック、および未充足時に次の工程へ進む案内を出さない旨がある。
  * `check_commit_verify`: 「コミット」節に push 成功の確認と、失敗時は完了・次工程案内を出さない旨がある。
  * `check_navigator`: 「カードの動き方」節に、ゲート未充足で次工程案内を出さない旨（「工程を進める案内」または「満た」と「次の工程」）がある。
  * `proceed-sections`: 「判定の手順」本文に `undeterminable`（または「判定不能」）を欠けにしないこと、および成果物はファイルが存在すること、が含まれる。
  * `part-sections`: 「次にお願いすること」に「工程を進める案内」または「満たしたとき」と「満たさないとき」（summary は「満たしたときだけ」で可）がある。

#### [MODIFY] `scripts/process/test/check_requirement_change_lanes_test.sh`

* 壊し方を足す: `drop-advance-gate`、`drop-commit-verify`、`nav-drop-gate`、`proceed-drop-undet`、`ask-drop-gate`。期待 PASS 行は現行 45 + 5 = **50**。

### prompts/manifest

#### [MODIFY] `rc-common.md`

* 「前提とやり直し」の後（または「返信」の前）に「工程を進める案内」を追加（仕様 R1 の 1〜3）。
* 「コミット」を R2 のとおりに書き直し。
* 「決定ログ」または新箇条で、完了時の観点書き直しと artifacts のファイル実在（R3）を書く。

#### [MODIFY] `rc-navigator.md`

* 「カードの動き方」にゲート未充足で完了・次工程案内を出さない旨。
* 「返信の形」に同趣旨。
* 悪い返信の見本に、ゲート未充足なのに次工程へ進む案内をする例を足す。

#### [MODIFY] 段階 7 + proceed 7

* 段階: 「次にお願いすること」をゲート分岐付きに。すること／決定ログに観点書き直しと check-report 実在。
* proceed: 判定の手順に undeterminable 注記とファイル実在。

## Step-by-Step Implementation Guide

1. 検査と自己試験を先に直し、現行ツリーでレッドを確かめる。
2. `rc-common`、`rc-navigator`、段階 7、proceed 7 を直す。
3. `./scripts/process/build.sh` でグリーン。
4. `tt prompt update`（cursor/codex/antigravity）。`source_digest` のみコミット可。
5. コミット → 遠方知識 → `git push` → 総合判定を本計画に追記。

## Verification Plan

### Automated Verification

1. Build & Unit Tests:
   ```bash
   ./scripts/process/build.sh
   ```
   * Log: `rc_lanes_check_ok`、`PASS:` 50 行、`Build pipeline PASSED`。

2. Integration Tests: 流さない（`tests/go.mod` 無し）。

3. E2E Tests: 足さない。Soft proceed は Kanban 上のみ。理由: ランタイムが本リポジトリに無い。

### 先に書く試験（レッド記録）

| 試験名 | 想定 | レッド記録 |
| :--- | :--- | :--- |
| `check_requirement_change_lanes.sh` | advance-gate 等で失敗 | （実装時） |
| 自己試験 5 件 | 各 rule | （実装時） |

### テスト項目設計セルフレビュー

1. 網羅性: ACS 文言とゲートの固定まで。実行時 Soft proceed は受け入れ。
2. 証拠: rule 名照合。
3. 迂回排除: 一時ディレクトリで壊す。
4. 依存: 健全確認のあと壊し方。

### 総合判定

Verification 後に §9 を記録する。

## Documentation

更新する `prompts/specifications` は無い。


## 実施結果と総合判定（2026-12-01）

### 総合判定結果

**判定**: ⚠️ 条件付き確認完了

#### テスト結果サマリ
- 全テスト数: 51 件（検査本実行 1、自己試験 50）
- 成功: 51 件
- 失敗: 0 件
- 事実上スキップ: 0 件

#### チェック項目の結果
| # | チェック項目 | 結果 | 備考 |
|---|------------|------|------|
| 1 | スキップ | ✅ | SKIP/TODO 無し |
| 2 | 部分的なエラー | ✅ | Build pipeline PASSED |
| 3 | 迂回による偽成功 | ✅ | 壊し方で rule 名照合 |
| 4 | アダプタ誤適用 | ✅ | tt prompt tags を検査が読む |
| 5 | テスト間依存 | ✅ | 一時ディレクトリ |
| 6 | カバレッジ | ⚠️ | ACS 文言まで。Kanban 上の Soft proceed は未確認 |
| 7 | 外部システム | ⚠️ | Kanban / Agent VM 未使用 |

#### 判定理由
文書と検査は仕様シナリオ 1〜4 を満たした。シナリオ 5〜7（Kanban 受け入れ）は残る。
