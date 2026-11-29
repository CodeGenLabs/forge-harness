[ [English](../en/guides.md) | 🌐 **Tiếng Việt** | [日本語](../ja/guides.md) ]
---

# Hướng dẫn & Tích hợp

Hướng dẫn tích hợp Forge vào quy trình phát triển thực tế, CI/CD và AI Agent.

---

## 1. Tích hợp AI Coding Agent

Forge tích hợp sẵn bộ 9 kỹ năng Agent Skill tại `src/forge/_skills/`. Bạn chỉ cần chạy `forge install --global` **1 lần duy nhất** (cài vào `~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/AGENTS.md`) để sử dụng cho mọi dự án mà không cần chép file skill vào từng thư mục:
* `forge`: Điều phối toàn bộ quy trình thay đổi và định tuyến Track.
* `investigate`: Khảo sát codebase và đề xuất candidate claims trước khi sửa code.
* `specify`: Định nghĩa yêu cầu delta, kịch bản kiểm thử và thiết kế/ADR (Track C).
* `plan-tasks`: Lập kế hoạch công việc theo từng bước kiểm thử được gắn mã `REQ-`.
* `implement`: Triển khai code theo TDD và đúng phạm vi quy định (`forge guard`).
* `curate-knowledge`: Giải trình claim-touch, phê chuẩn candidate và bảo trì tri thức.
* `bootstrap`: Tiếp quản codebase có sẵn qua quy trình 3 bước.
* `interface`: Ràng buộc hợp đồng giao diện (`commands.ui`), 6 trục Theme động, đa ngôn ngữ `i18n` không hardcode và 3 trụ cột tối ưu Mobile (`320px-375px`).
* `ui-ux`: Quy trình thiết kế & kiểm định UI/UX (`design-system`, `wireframe`, `mockup`, `refine-block`, `critique`, `polish`, `document`) kèm kho tri thức 10 nguồn và `scripts/probe.mjs`.

---

## 3. Vòng lặp Code nhanh & Git Hook lúc Merge

Để giữ thao tác commit trên nhánh feature tức thì mà vẫn bảo vệ nhánh `main`:
```bash
# Hook pre-commit chỉ quét AST/store nhanh (không chạy test, không hỏi stdin)
forge hooks install

# Hoặc commit 0 giây trên nhánh feature, chỉ chạy forge check + drift --store khi push lên main/master
forge hooks install --stage pre-push
```
Trong lúc sửa code từng bước, dùng targeted test + `forge check --fast`; chỉ chạy `forge sync derived` và `forge verify --change <N> --sync` 1 lần trước khi merge vào `main`.

Tạo file `.github/workflows/forge.yml`:
```yaml
name: Forge Verification

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  forge-check:
    name: Check Invariants & Claims
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: '3.11'

      - name: Install Forge
        run: pip install git+https://github.com/CodeGenLabs/forge-harness.git

      - name: Doctor Check
        run: forge doctor

      - name: Run Forge Check
        run: forge check
```

---

## 4. Chạy song song với Google Antigravity `/swarm`

Các packaged skills của Forge (`src/forge/_skills/`) luôn trung lập với mọi host theo Hiến pháp #12. Quy tắc điều phối riêng cho Antigravity được xuất độc lập qua `forge install --host antigravity` (hoặc `forge install --global`) vào `.agent/rules/forge.md` (và `~/.gemini/config/rules/forge.md`).

### Khi nào dùng `/swarm` và khi nào chạy tuần tự

- **Nên dùng `/swarm`:**
  - **Bootstrap Pass 2:** Chia 3–5 topic độc lập để mỗi worker đọc code và ghi thẳng `docs/system/candidates/<topic>.md` kèm AST anchor.
  - **Track C Investigate (read-only):** Tách luồng đọc entry point, tra cứu claim/test (`forge trace`), phân tích edge case/rủi ro và kiểm tra `forge drift` trước khi tổng hợp `investigation.md`.
  - **Parallel Wave Implementation:** Sau khi `forge gate analyze:post --change <N>` pass và bạn chọn **Parallel** ở Decision Gate, chạy song song các wave có `>= 3` task với `[scope: ...]` không giao nhau.
- **Không dùng `/swarm`:** Các task Track A (probe) hoặc Track B nhỏ (1–2 task phụ thuộc chặt) để tránh tốn quota và chi phí điều phối không cần thiết.

### 5 nguyên tắc bắt buộc khi chạy Forge với `/swarm`

1. **Chia Wave & Cô lập Workspace:** Chạy tuần tự mọi task `[BLOCKING]` trước. Các worker sửa code song song bắt buộc chạy trong `workspace: "share"` với phạm vi file tách biệt; các investigator chỉ đọc và `@verifier` dùng `workspace: "inherit"`.
2. **Single Writer cho metadata Harness:** Chỉ Coordinator được phép sửa `changes/<n>/tasks.md`, `changes/<n>/impact.md` và `docs/system/derived/`. Worker chỉ sửa source và test trong `[scope: ...]` được giao (kèm `# @covers REQ-...`), rồi báo cáo tóm tắt diff và claim đã chạm lên message board.
3. **`@verifier` phản biện độc lập:** Mỗi wave triển khai phải đi kèm một `@verifier` (khuyên dùng khác model với worker) để kiểm tra TDD/`@covers`, chạy targeted tests, `forge check --fast --change <N>` và `forge guard --change <N> --paths ...`.
4. **Land trước khi `kill`:** Coordinator phải merge/land toàn bộ thay đổi đã duyệt từ worker về nhánh `change/<slug>` **trước khi** `kill` worker để tránh mất dữ liệu trong `share` workspace.
5. **Evidence hậu hợp nhất & Giữ nguyên Human Gates (G1 / G4 / G5):** Sau khi land thay đổi từ worker về nhánh feature, chạy `capture-evidence` tự động (ưu tiên Playwright headless, fallback sang `browser` subagent; đi từ trang chính qua Desktop `1440x900` + Mobile `375x812` tối đa 3–5 case tiêu biểu, hoặc ghi `--mode skip --reason` theo 4 tiêu chí `non-visual`, `repetitive-pattern`, `trivial-tweak`, `env-blocked`; ghi lỗi ngoài scope vào `## Incidental Findings`) và `forge evidence check --change <N>` trước khi chạy `forge verify --change <N> --sync`, `forge check` và `forge drift --store`. Không vượt qua G1/G4/G5 và luôn dừng tại G5.

### 3 Prompt mẫu sẵn sàng dùng với `/swarm`

#### 1. Bootstrap Pass 2 (Khảo sát codebase)
````prompt
/swarm Run Forge Bootstrap Pass 2 on this repository after `forge bootstrap derive`.
Split the codebase into 3-4 independent topics (pitfalls/rules, domain concepts, core modules) with one worker per topic (`workspace: "inherit"`).
Each worker writes its own `docs/system/candidates/<topic>.md` directly with real AST anchors, `confidence`, `evidence-from:`, and `## Uncertain`.
Add a `@verifier` to run `forge check --scope candidates`, enforce the 40-candidate cap, and prune restatements before stopping for human Pass 3 review.
````

#### 2. Track C Read-Only Investigation
````prompt
/swarm Investigate change <N> (`changes/<NNNN>-<slug>/`) in read-only mode (`workspace: "inherit"`).
Spawn three investigators:
- `@entry-trace`: trace entry points and end-to-end call flow from `docs/system/derived/inventory.json`.
- `@tests-claims`: run `forge trace` on relevant domain terms and inspect existing tests.
- `@edges-drift`: inspect error/concurrency boundaries and run `forge drift --changed` on touched anchors.
Cross-check findings on the board with exact `path#symbol` references, then synthesize `changes/<NNNN>-<slug>/investigation.md` and stop before `specify`.
````

#### 3. Parallel Wave Implementation (Sau Decision Gate)
````prompt
/swarm Execute the approved parallel wave of unchecked tasks in `changes/<NNNN>-<slug>/tasks.md` on branch `change/<slug>`.
Rules:
1. Run `[BLOCKING]` tasks first; dispatch only tasks with disjoint `[scope: ...]` boundaries to named workers using `workspace: "share"`.
2. Single Writer: workers must NOT edit `tasks.md`, `impact.md`, or `docs/system/derived/`. Workers write failing `@covers REQ-...` tests first, implement minimal passing code inside their scope, run targeted tests, and report diff summaries + touched files on the board.
3. Add a `@verifier` (cross-model if available) to audit diffs, verify `@covers` tags, and run targeted tests plus `forge check --fast --change <N>`.
4. Coordinator lands/merges approved worker changes onto `change/<slug>` before killing any worker, ticks `tasks.md`, runs `forge impact --change <N>`, and stops before Gate G5.
````
