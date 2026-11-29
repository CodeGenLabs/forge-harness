[ [English](../en/guides.md) | [Tiếng Việt](../vi/guides.md) | 🌐 **日本語** ]
---

# ガイドとCI/CD

実務環境へのForgeの導入方法について解説します。

---

## 1. AIエージェントとの協調
Forge は `src/forge/_skills/` に全9種類の標準スキル（`forge`, `investigate`, `specify`, `plan-tasks`, `implement`, `curate-knowledge`, `bootstrap`, `interface`, `ui-ux`）を備えています。`forge install --global` を1回実行するだけで、ユーザーのグローバル領域（`~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/AGENTS.md`）に導入され、各プロジェクトフォルダへスキルファイルをコピーすることなく全プロジェクトで利用できます。

---

## 3. 高速開発ループとマージ時ガードフック

フィーチャーブランチ上の開発を高速に保ちつつ `main` を保護するには:
```bash
# AST・ストア検証のみの高速 pre-commit フック（テストは実行しません）
forge hooks install

# またはフィーチャーブランチ上のコミットを即時完了させ、main/master へのプッシュ時のみ検査する pre-push フック
forge hooks install --stage pre-push
```
開発中は対象テストと `forge check --fast` のみを実行し、`forge sync derived` とフル `forge verify --change <N> --sync` は `main` へのマージ前に1度だけ実行します。

---

## 2. GitHub Actions CI連携
`.github/workflows/forge.yml`:
```yaml
name: Forge Verification

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  forge-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v7
        with:
          python-version: '3.11'
      - run: pip install git+https://github.com/CodeGenLabs/forge-harness.git
      - run: forge check
```

---

## 4. Google Antigravity `/swarm` による並列実行

Forge のパッケージ済みスキル（`src/forge/_skills/`）は憲法 #12 に従いホスト中立を保ちます。Antigravity 固有の並列実行ルールは `forge install --host antigravity`（または `forge install --global`）を通じて `.agent/rules/forge.md`（および `~/.gemini/config/rules/forge.md`）へ分離出力されます。

### `/swarm` を使うべき場面と逐次実行を選ぶべき場面

- **`/swarm` が適している場面:**
  - **Bootstrap Pass 2:** 3〜5 個の独立したトピックに分割し、各ワーカーが AST アンカー付きの `docs/system/candidates/<topic>.md` を直接記述する場面。
  - **Track C 読み取り専用調査:** エントリポイント追跡、既存テスト・クレーム調査（`forge trace`）、境界・並行性リスク分析、`forge drift` 確認を並列化して `investigation.md` に統合する場面。
  - **並列ウェーブ実装:** `forge gate analyze:post --change <N>` 通過後、Decision Gate で **Parallel** が選択され、互いに交差しない `[scope: ...]` を持つタスクが 3 件以上ある場面。
- **`/swarm` を避ける場面:** Track A の検証スパイクや、密結合した 1〜2 件の Track B 小規模変更（単一エージェントの方がクオータ消費と統合コストを抑えられます）。

### Forge Swarm 運用 5 原則

1. **ウェーブ順序とワークスペース分離:** `[BLOCKING]` タスクを先に逐次実行します。コードを編集する並列ワーカーは重複しないファイル範囲で `workspace: "share"` を使用し、読み取り専用調査員と `@verifier` は `workspace: "inherit"` を使用します。
2. **Harness メタデータの Single Writer:** `changes/<n>/tasks.md`、`changes/<n>/impact.md`、`docs/system/derived/` を編集できるのは Coordinator のみです。ワーカーは担当スコープ内のソースとテスト（`# @covers REQ-...` 付き）のみを編集し、差分要約と接触したクレームをボードへ報告します。
3. **独立した `@verifier`:** 各実装ウェーブには独立した `@verifier`（異なるモデル推奨）を配置し、TDD / `@covers` 準拠、対象テスト、`forge check --fast --change <N>`、`forge guard --change <N> --paths ...` を検証します。
4. **`kill` 前の安全なマージ:** 承認されたワーカーの変更を必ずフィーチャーブランチ（`change/<slug>`）へマージ・取り込みしてからワーカーを `kill` し、`share` ワークスペースの消失を防ぎます。
5. **マージ後の証跡取得と Human Gates（G1 / G4 / G5）の厳守:** ワーカーの変更をフィーチャーブランチへ取り込んだ後、自律型 `capture-evidence`（ヘッドレス Playwright 優先、`browser` サブエージェントへフォールバック。エントリポイントからのフローを Desktop `1440x900`・Mobile `375x812` で代表3〜5件撮影、または `non-visual` / `repetitive-pattern` / `trivial-tweak` / `env-blocked` の4基準で `--mode skip --reason` を記録し、スコープ外不具合は `## Incidental Findings` に記載）および `forge evidence check --change <N>` を実行してから `forge verify --change <N> --sync`、`forge check`、`forge drift --store` を実行し、Gate G5 で停止します。

### そのまま使える `/swarm` プロンプト例

#### 1. Bootstrap Pass 2（候補クレーム調査）
````prompt
/swarm Run Forge Bootstrap Pass 2 on this repository after `forge bootstrap derive`.
Split the codebase into 3-4 independent topics (pitfalls/rules, domain concepts, core modules) with one worker per topic (`workspace: "inherit"`).
Each worker writes its own `docs/system/candidates/<topic>.md` directly with real AST anchors, `confidence`, `evidence-from:`, and `## Uncertain`.
Add a `@verifier` to run `forge check --scope candidates`, enforce the 40-candidate cap, and prune restatements before stopping for human Pass 3 review.
````

#### 2. Track C 読み取り専用調査
````prompt
/swarm Investigate change <N> (`changes/<NNNN>-<slug>/`) in read-only mode (`workspace: "inherit"`).
Spawn three investigators:
- `@entry-trace`: trace entry points and end-to-end call flow from `docs/system/derived/inventory.json`.
- `@tests-claims`: run `forge trace` on relevant domain terms and inspect existing tests.
- `@edges-drift`: inspect error/concurrency boundaries and run `forge drift --changed` on touched anchors.
Cross-check findings on the board with exact `path#symbol` references, then synthesize `changes/<NNNN>-<slug>/investigation.md` and stop before `specify`.
````

#### 3. 並列ウェーブ実装（Decision Gate 後）
````prompt
/swarm Execute the approved parallel wave of unchecked tasks in `changes/<NNNN>-<slug>/tasks.md` on branch `change/<slug>`.
Rules:
1. Run `[BLOCKING]` tasks first; dispatch only tasks with disjoint `[scope: ...]` boundaries to named workers using `workspace: "share"`.
2. Single Writer: workers must NOT edit `tasks.md`, `impact.md`, or `docs/system/derived/`. Workers write failing `@covers REQ-...` tests first, implement minimal passing code inside their scope, run targeted tests, and report diff summaries + touched files on the board.
3. Add a `@verifier` (cross-model if available) to audit diffs, verify `@covers` tags, and run targeted tests plus `forge check --fast --change <N>`.
4. Coordinator lands/merges approved worker changes onto `change/<slug>` before killing any worker, ticks `tasks.md`, runs `forge impact --change <N>`, and stops before Gate G5.
````
