# WORKFLOW.md — Vòng đời Phát triển & Hệ thống Gates

Tài liệu quy định chi tiết về **Vòng đời Phát triển Thay đổi (Change Lifecycle)** và **Hệ thống Cổng kiểm soát (Gates)** của Forge.

Mọi giai đoạn dưới đây đều là một node trong đồ thị phụ thuộc (Artifact DAG) được khai báo rõ ràng, được kiểm soát bởi các bài kiểm tra cơ học mang tính xác định (exit codes) tại các điểm then chốt, và được điều tiết linh hoạt theo quy mô thông qua Bộ định tuyến 3 Track.

---

## 0. Hai Nguyên tắc Thực thi Cốt lõi

1. **Đồ thị Artifact (DAG) là dữ liệu:**  
   File cấu hình `.forge/schema/<track>.yaml` khai báo các artifact với các trường `id`, `generates`, `requires`, `reads`, `instruction`. Thứ tự thực hiện được tính toán bằng thuật toán đồ thị, không phải nhắc nhở bằng prompt. Trạng thái hoàn thành được phái sinh trực tiếp từ sự tồn tại của tệp trên đĩa — một artifact được coi là hoàn thành khi và chỉ khi tệp khai báo trong `generates` tồn tại. Do đó, không có tệp trạng thái nào có thể bị mất đồng bộ.
2. **Cổng kiểm soát (Gates) là các mã thoát lệnh (Exit Codes):**  
   Một cổng kiểm soát có cấu trúc: `{point, check, blocking, onError}`. Lệnh `forge gate <point>` chạy toàn bộ các phép kiểm tra cơ học đã đăng ký tại điểm đó và trả về mã thoát khác 0 nếu có bất kỳ kiểm tra dạng chặn (blocking) nào thất bại. Quy trình không dựa dẫm vào những câu dặn dò mơ hồ như "AI hãy cẩn thận".

Các điểm đặt cổng (do kernel cố định, `forge gate --help` in danh sách hiện tại): `investigate:pre`, `spec:post`, `impact:post`, `analyze:post`, `implement:pre`, `implement:task:post`, `verify:post`, `sync:pre`, `converge:post`. Không có cổng sau `proposal`, `design` hay `tasks`: các artifact đó do DAG kiểm tra.

---

## 1. Bộ định tuyến 3 Track (Scale Router)

Việc phân loại quy mô diễn ra một lần duy nhất, công khai, ngay khi bắt đầu giai đoạn `understand`. Cơ chế chuyển đổi là **bánh cóc một chiều (one-way ratchet)**: khi phát hiện độ phức tạp tiềm ẩn, hệ thống sẽ nâng cấp Track và ghi nhận lại lý do; tuyệt đối không có cơ chế hạ cấp Track.

| Đặc tính | **Track A — Thăm dò (Probe)** | **Track B — Có giới hạn (Bounded)** | **Track C — Cấu trúc (Structural)** |
|---|---|---|---|
| **Khi nào áp dụng** | Câu hỏi khảo sát, spike nghiên cứu, code thử nghiệm vứt bỏ. "Có khả thi không?", "Thử nghiệm thư viện mới". | Thay đổi có phạm vi rõ ràng trong một luồng **đã tồn tại sẵn** trong repository và không chạm vào bất kỳ claim `ARC-`, `API-`, hay `DAT-` nào. | Xây dựng tính năng/hệ thống con mới; thay đổi ranh giới module, public API, data schema; chạm vào invariant hoặc bảo mật/migration. |
| **Artifacts bắt buộc** | Không có (trả lời trực tiếp trong chat). | `proposal.md`, `spec/` (nếu thay đổi logic), `tasks.md`. | Đầy đủ: `proposal.md`, `spec/`, `impact.md`, `design.md` (ADR), `tasks.md`. |
| **Các giai đoạn chạy** | `understand` ➔ `investigate`. | `understand` ➔ `investigate` ➔ `spec?` ➔ `tasks` ➔ `implement` ➔ `verify` ➔ `sync` ➔ `converge`. | Chạy toàn bộ các giai đoạn từ đầu đến cuối. |
| **Cổng con người duyệt** | G1. | G1, G5. | G1, G2, G3, G5 (và G4/G6 nếu chạm điều kiện dừng). |
| **Ngân sách mặc định** | 15 bước / 10 phút. | 60 bước / 45 phút. | Không giới hạn tổng, áp dụng giới hạn theo từng task nhỏ. |
| **Mã nguồn có giữ lại?** | Không (code nháp bỏ đi). | Có. | Có. |

### Các điều kiện tự động nâng cấp Track
Cần nâng cấp B ➔ C bằng `forge change track <N> --to C --reason "<lý do>"` khi phát hiện:
- Bán kính ảnh hưởng (blast radius) chạm vào bất kỳ Claim loại `ARC-`, `API-`, hoặc `DAT-` nào.
- Thay đổi thêm một public route, public export, hoặc file migration cơ sở dữ liệu.
- Số file nằm trong phạm vi thay đổi vượt quá ngưỡng quy định (mặc định > 15 file).

> **Nguyên tắc chống phản khuôn mẫu:** Ý nghĩ *"Việc này quá đơn giản để cần viết spec"* chính là tín hiệu nhắc nhở cần phải chọn Track nặng hơn. Thứ co giãn theo sự đơn giản là *độ dài của artifact* (một spec delta có thể chỉ dài 5 dòng), tuyệt đối không phải là *sự bỏ qua quy trình*.

---

## 2. Vòng đời Thay đổi Hoàn chỉnh (Lifecycle DAG)

```mermaid
flowchart TD
    Req(["Yêu cầu từ người dùng"]) --> U["1. understand<br><i>G1: Người duyệt Track</i>"]
    U --> Inv["2. investigate<br><i>Khảo sát code hiện hữu</i>"]
    Inv --> Sp["3. spec<br><i>G2: Người duyệt Spec (Track C)</i>"]
    Sp --> Imp["4. impact<br><i>Phân tích Claim-Touch</i>"]
    Imp --> Des["5. design & ADR<br><i>G3: Người duyệt Kiến trúc (Track C)</i>"]
    Des --> An["6. analyze<br><i>Kiểm tra tính nhất quán</i>"]
    An --> Tk["7. tasks<br><i>Lập danh sách Task TDD</i>"]
    Tk --> Impl["8. implement<br><i>TDD Red-Green-Refactor theo task</i>"]
    Impl --> Ver["9. verify<br><i>Kiểm chứng cơ học 8 điều kiện</i>"]
    Ver --> Sy["10. sync<br><i>G5: Người duyệt cập nhật Tri thức</i>"]
    Sy --> Conv["11. converge<br><i>Lưu trữ vào archive/</i>"]
```

### Hai quyết định thiết kế tinh gọn:
- **Không có file `tests.md` riêng biệt:** Kế hoạch kiểm thử được tích hợp trực tiếp vào kịch bản của spec và chu trình TDD (Red ➔ Green) của từng task trong `implement`. Viết riêng một file mô tả các test chưa tồn tại chỉ là sự lãng phí tài nguyên.
- **Không có file `verification.md` viết tay:** Báo cáo nghiệm thu được máy tự động sinh ra dưới dạng `verification.json` dựa trên bằng chứng thực tế từ test runner và linter. Việc viết tay báo cáo nghiệm thu là kẽ hở để người ta tùy tiện ghi "mọi thứ đã pass" mà không thực sự chạy kiểm chứng.

---

## 3. Chi tiết Từng Giai đoạn (Phase Reference)

### 3.1 `understand` (Thấu hiểu & Định tuyến)
- **Mục đích:** Phát biểu lại yêu cầu bằng ngôn ngữ rõ ràng, chọn Track phù hợp, và liệt kê các giả định chưa rõ. Tuyệt đối chưa sửa code hay lập kế hoạch chi tiết.
- **Cổng con người duyệt (G1):** Người dùng xác nhận lại ý định và Track đã chọn.
- **Lệnh CLI:** `forge change new "<tên>" --track <A|B|C>`

### 3.2 `investigate` (Điều tra Hiện trạng)
- **Mục đích:** Đọc hiểu code hiện có trước khi sửa đổi. Xác định các quy tắc ngầm, hàm liên quan và các candidate claim.
- **Nguyên tắc:** Điều tra nguyên nhân gốc rễ trước khi nghĩ đến giải pháp.
- **Lệnh CLI:** `forge instructions proposal --change <N>` (kèm `forge status` và `forge trace <ID>`)

### 3.3 `spec` (Đặc tả Delta Requirements)
- **Mục đích:** Chuyển đổi ý định thành các yêu cầu logic (`REQ-xxx`) và các kịch bản kiểm thử (`SCN-xxx`).
- **Đầu ra:** Thư mục `changes/NNNN/spec/*.md`.
- **Cổng kiểm soát:** `forge gate spec:post --change <N>` (Kiểm tra ngữ pháp đặc tả, bắt buộc mọi yêu cầu phải có mã ID và kịch bản đi kèm).
- **Cổng con người duyệt (G2):** Người dùng duyệt đặc tả trước khi đi tiếp (đối với Track C).

### 3.4 `impact` (Phân tích Bán kính Ảnh hưởng & Claim-Touch)
- **Mục đích:** Sử dụng đồ thị phụ thuộc và cấu trúc code để tính toán chính xác những file và Claim nào bị ảnh hưởng.
- **Đầu ra:** File `changes/NNNN/impact.md`.
- **Cổng kiểm soát:** `forge gate impact:post --change <N>` (báo cáo tập claim bị chạm để tham khảo; cổng `sync:pre` và `forge verify` mới là điểm chặn bắt buộc **Quy tắc Claim-Touch**: mọi Claim giao cắt git diff phải được giải trình là `Unaffected`, `Updated`, hoặc `Superseded`).

### 3.5 `design` (Thiết kế & Quyết định Kiến trúc)
- **Mục đích:** Chọn giải pháp kỹ thuật, cân nhắc các phương án đánh đổi, và soạn thảo Quyết định Kiến trúc (ADR) nếu có thay đổi mang tính cấu trúc.
- **Đầu ra:** `changes/NNNN/design.md` và file ADR trong `docs/system/decisions/`.
- **Cổng con người duyệt (G3):** Người dùng duyệt thiết kế kiến trúc và ADR.

### 3.6 `analyze` (Kiểm định Nhất quán)
- **Mục đích:** Chạy kiểm tra tĩnh toàn diện mà không sửa đổi file nào: đảm bảo mọi Requirement trong Spec đều có giải pháp thiết kế tương ứng.
- **Cổng kiểm soát:** `forge gate analyze:post --change <N>`

### 3.7 `tasks` (Lập Kế hoạch Nhiệm vụ TDD)
- **Mục đích:** Phân rã thiết kế thành danh sách các task nhỏ, có thể kiểm thử độc lập, mỗi task bắt buộc phải gắn thẻ mã Requirement mà nó giải quyết (`[REQ-xxx]`).
- **Đầu ra:** `changes/NNNN/tasks.md`.
- **Cổng kiểm soát:** `forge gate analyze:post --change <N>` (mọi Requirement đều có task tương ứng)

### 3.8 `implement` (Triển khai theo chuẩn TDD)
- **Mục đích:** Thực thi từng task một cách kỷ luật theo đúng chu trình:
  1. **ĐỎ (Red):** Viết bài kiểm thử trước, chạy thử để chứng kiến bài test thất bại thực sự.
  2. **XANH (Green):** Viết lượng code tối thiểu để bài test vượt qua.
  3. **REFACTOR:** Tối ưu hóa code cho sạch đẹp.
- **Ranh giới:** AI chỉ được phép sửa đổi trong phạm vi file đã khai báo cho task đó.

### 3.9 `verify` (Kiểm chứng Cơ học Toàn diện)
- **Mục đích:** Nghiệm thu chất lượng độc lập bằng máy móc trước khi hợp nhất vào `main`.
- **Lệnh CLI:** `forge verify --change <N> --sync` (hoặc `forge verify --change <N> --fast` khi lặp nhanh trên nhánh feature)
- **14 tín hiệu cổng kiểm tra cho các điều kiện Definition-of-Done:**
  1. Các lệnh toolchain (`build`, `typecheck`, `lint`, `tests`, `ui`) đều pass (`build` chạy trước khi chạy song song các lệnh còn lại).
  2. `requirement_cover`: Mọi `REQ-*` đều có ít nhất một test gắn `@covers`.
  3. `claim_evidence`: Mọi claim `enforced` trong vùng chạm đều còn chứng minh được qua `evidence:`.
  4. `claim_touch`: Đã giải trình đủ tập claim bị chạm trong `impact.md` (hoặc `proposal.md` ở Track B).
  5. `functional_evidence`: Đã có `evidence/walkthrough.md` hợp lệ hoặc `skip_evidence` kèm lý do rõ ràng (`skipped` ở chế độ `--fast`).
  6. `drift`: Không còn mục drift mở chưa waive chạm vào các claim của change (`--waive drift`).
  7. `debt`: Kiểm tra nợ mới so với mốc đầu change.
  8. `derived_fresh`: Tầng `docs/system/derived/` khớp hoàn toàn với `HEAD` (`forge sync derived`).
  9. `no_new_skips`: Đối chiếu từng test bị bỏ qua với baseline đã duyệt.
  10. `input_freshness` so sánh đầu vào trước và sau khi chạy, rồi kiểm tra lại khi sử dụng báo cáo.
- **Đầu ra:** File `changes/NNNN/verification.json` mang kết quả xác thực cơ học (`forge archive` yêu cầu bản chạy đầy đủ, không chấp nhận `--fast`).

Trong `.forge/config.yaml`, chọn điều kiện bắt buộc bằng danh sách sau. Chỉ chấp nhận `debt` và `no_new_skips`.

```yaml
verification:
  required_pending: [no_new_skips]
```

| Trạng thái | Kết quả |
|---|---|
| `fail` | Ưu tiên cao nhất, mã thoát 1 |
| `unavailable`, cấu hình sai hoặc `pending` bắt buộc | `unproven`, mã thoát 1 |
| `pending` thông thường | Cảnh báo, vẫn có thể đạt. Mặc định danh sách bắt buộc là `[]` |
| `skipped` | Ghi nhận lệnh khai báo `none`, không tính là đã chạy |
| `waived` | Chỉ cho phép với `drift` hoặc `debt` không bắt buộc |
| Báo cáo cũ hoặc `--fast` | Chặn archive thông thường. `--force` vẫn ghi lại lý do chặn |

JSON giữ `pending` và bổ sung `advisory_pending`, `blocking_pending`, `policy_error`.

### 3.10 `sync` (Đồng bộ Tri thức Hệ thống)
- **Mục đích:** Gập (fold) các đặc tả delta trong change vào tài liệu năng lực vĩnh viễn của hệ thống tại `docs/system/`, cập nhật commit hash cho các anchor, và xử lý các mục trong sổ cái độ lệch.
- **Cổng con người duyệt (G5):** Người dùng xác nhận việc cập nhật tri thức vĩnh viễn.

### 3.11 `converge` (Lưu trữ Hoàn tất)
- **Mục đích:** Di chuyển thư mục `changes/NNNN/` vào `changes/archive/` ở trạng thái chỉ-đọc.
- **Lệnh CLI:** `forge archive --change <N>`

---

## 4. Hệ thống Cổng Phê duyệt của Con người (Human Gates)

Forge thiết kế số lượng cổng con người duyệt ở mức tối thiểu cần thiết để không làm đình trệ công việc nhưng vẫn giữ được quyền kiểm soát chiến lược:

| Cổng | Tên cổng | Giai đoạn | Thẩm quyền của con người |
|:---:|---|---|---|
| **G1** | Phê duyệt Ý định & Track | `understand` | Xác nhận mục tiêu nghiệp vụ và quy mô Track (A/B/C) |
| **G2** | Phê duyệt Đặc tả | `spec` | Xác nhận các yêu cầu delta và kịch bản kiểm thử (Track C) |
| **G3** | Phê duyệt Kiến trúc | `design` | Phê duyệt phương án thiết kế và các quyết định ADR (Track C) |
| **G4** | Dừng khẩn cấp: Di chuyển dữ liệu | `tasks` / `implement` | Kích hoạt khi có migration dữ liệu có tính hủy diệt |
| **G5** | Phê duyệt Tri thức Vĩnh viễn | `sync` | Xác nhận việc cập nhật vào kho tri thức `docs/system/` |
| **G6** | Dừng khẩn cấp: Rủi ro bảo mật | Mọi lúc | Kích hoạt khi thay đổi chạm vào chứng thực, phân quyền hoặc khóa bí mật |

---

## 5. Điều phối Vòng lặp Nhanh & Merge Gate

Trong file `.forge/config.yaml`, Forge mặc định bật `workflow.verify_on_merge_only: true` để tránh chạy `forge verify` đầy đủ hay `forge sync derived` sau từng prompt trên nhánh feature:

```yaml
protect_main: true
workflow:
  verify_on_merge_only: true
commands:
  test_fast: "pytest -q tests/unit"
  test: "pytest -q"
```

---

## 6. Adaptive Clarify Gate & Bằng chứng Chức năng (`forge evidence`)

- **Adaptive Clarify Gate (`forge`):** Đọc hiện trạng mã nguồn trước (`forge status`) và quét 5 trục mơ hồ (Phạm vi/Non-Goals, Luồng & Biên, Trạng thái & Dữ liệu, Phân quyền, Đánh đổi thiết kế). Nếu còn điểm chưa rõ, dừng hỏi tối đa 3–5 câu trắc nghiệm kèm đề xuất và chốt **In-Scope / Out-of-Scope** trước khi viết `spec/` và `tasks.md`.
- **Tạo bằng chứng & Tài liệu hướng dẫn (`capture-evidence`):** Sau khi hoàn thành task, chạy `forge evidence plan --change <N>` để nhận diện loại dự án (`web`, `hybrid`, `api`, `cli`, `library`) và gom danh sách case (`P0`/`P1`/`P2`). Agent tự quyết định chụp tối đa 3–5 case tiêu biểu (`--cases`/`--max`, với `web`/`hybrid` đi từ trang chính qua cặp Desktop `1440x900` và Mobile `375x812`) HOẶC bỏ qua bằng `--mode skip --reason "<mã>: <lý do>"` (`non-visual`, `repetitive-pattern`, `trivial-tweak`, `env-blocked`), sửa ngay lỗi trong scope kèm regression test, ghi lỗi ngoài scope vào `## Incidental Findings` để báo ở Gate G5, kiểm chứng bằng `forge evidence check --change <N>`, và chạy `forge evidence publish --change <N>` cho tính năng mới.
*Khi code lặp trên nhánh feature, chỉ chạy targeted test hoặc `forge check --fast` / `forge verify --fast`. Khi chốt merge vào `main`, chạy một lần `forge verify --change <N> --sync` + `forge check` + `forge drift --store` (hoặc cài `forge hooks install --stage pre-push`).*

### Đo nợ kỹ thuật, test bị bỏ qua và quy tắc của claim

Forge so sánh các checkbox chưa hoàn tất trong `docs/system/DEBT.md` và các dấu TODO, FIXME, HACK, XXX trong chú thích Python với mốc đầu change. Chuyển dòng trong cùng file không tạo nợ mới. Dự án chưa có sổ nợ giữ trạng thái pending.

Khi có `.forge/skip-baseline.json`, lệnh test phải ghi JUnit XML mới vào đường dẫn `FORGE_JUNIT_XML`. Runner toàn bộ suite đã hỗ trợ. Danh sách `skipped` lấy từ kết quả đã duyệt theo định danh `classname::name`, gồm cả tham số. Đổi test bị bỏ qua vẫn bị phát hiện dù tổng số không đổi. Việc thêm ngoại lệ cùng change không che được lỗi mới. Thiếu kết quả là unproven. Chạy nhanh hoặc chưa có baseline thì phép đo này vẫn pending.

Mỗi file YAML trong `.forge/rules/` liên kết `claim` đã duyệt với file Python `path` và hàm `symbol`. Hàm cần chú thích `forge:<ID>` tương ứng. Lần xuất hiện đầu tiên của các lời gọi trong `order` phải theo đúng thứ tự trong mã nguồn. Đây là kiểm tra tĩnh bổ sung cho test thực thi. Vi phạm chặn verify và archive kể cả khi miễn kiểm tra drift trong sổ.
