# Forge Harness · Roadmap triển khai F01–F25

**Repo** `2609-forge-harness` · **Mốc khảo sát** `12c840869b` · **Trạng thái** Đề xuất, chưa triển khai hay phê duyệt kiến trúc.

Mục tiêu đầu tiên là để người dùng tin rằng đúng mã nguồn đã được kiểm tra. Sau đó giúp agent tiếp nhận công việc giữa các phiên, giảm số lần phải hỏi lại và đo được lợi ích của từng cải tiến. Giữ kernel chạy xác định được từ đầu vào. Mọi đánh giá cần model nằm ngoài kernel.

## 1. Giao việc trong một phút

Sao chép đoạn dưới, đính kèm file này và cấp cho AI quyền đọc repo. Thay F01 bằng mã cần làm. Nếu giao nhiều phiên, gửi kèm biên bản bàn giao gần nhất.

~~~text
Hãy thực hiện riêng F01 trong roadmap Forge đính kèm. Đọc AGENTS.md,
chạy forge status, kiểm tra Git và đối chiếu hiện trạng với commit khảo sát.
Đọc skill forge bằng forge skill show forge nếu CLI chưa hỗ trợ read.
Tìm change đang làm và kiểm tra các phụ thuộc trước khi mở change mới.
Nếu hành vi đã có, chứng minh bằng test và báo phần còn thiếu.
Chốt phạm vi, track, REQ và kế hoạch theo gate của repo. Sau khi được
phép triển khai, làm từng task theo TDD, chạy test đúng phạm vi.
Không tự mở rộng sang mã F khác. Không tự merge, push hay ratify claim.
Trả lại biên bản theo mục 6, gồm bằng chứng, giới hạn và bước tiếp theo.
~~~

**Ví dụ giao F03** — Yêu cầu AI chứng minh report ở A có thể được dùng lại sau khi sửa code thành B, rồi sửa và chứng minh cả archive lẫn gate cùng từ chối. Nếu không tái hiện được, yêu cầu giải thích cơ chế đang bảo vệ B trước khi đề xuất sửa.

## 2. Quy tắc thực hiện

- Mã F là đầu mục roadmap. Một F lớn có thể cần nhiều change. Tạo REQ theo quy ước repo cho từng hành vi. Không dùng mã F thay cho REQ hay đánh dấu xong toàn bộ F khi mới xong một lát cắt.
- Đường dẫn bên dưới tương đối với gốc repo. Đường dẫn module viết ngắn như `verify.py` thuộc `src/forge/`. Đây là điểm đọc đầu tiên, phạm vi được phép sửa phải ghi trong task. Tên lệnh mới và định dạng dữ liệu đề xuất cần chốt ở bước spec.
- Trước khi làm, chạy `git status -sb`, `git rev-parse HEAD`, `forge status`, `forge skill show forge`. Xác nhận CLI dùng đúng checkout. Đọc claim và test liên quan. Không ghi đè thay đổi đang có. Nếu có change tương ứng, dùng `forge change show <N>` để tiếp tục.
- Nếu còn mơ hồ, hỏi 3–5 câu có lựa chọn và mặc định đề xuất. Chốt trong/ngoài phạm vi. Track B cho sửa hành vi cục bộ khi phù hợp. Track C khi thêm CLI công khai, thay đổi mô hình dữ liệu, invariant, ranh giới thành phần hoặc chạm ARC-/API-/DAT-. Theo quy tắc hiện hành nếu repo đã thay đổi.
- Khi mở change mới, chạy `forge change new "<title>" --track <B|C> --branch` với một track thực. Kiểm tra branch trước khi ghi spec/code. Trước khi F02 được sửa, kiểm tra cả metadata còn sót nếu checkout lỗi. Không tự xóa dữ liệu chưa xác định chủ sở hữu.
- Theo DAG của change và các skill investigate → specify → plan-tasks → implement → capture-evidence → curate-knowledge khi áp dụng. Trình kế hoạch gồm file, ngân sách, điều kiện dừng và lựa chọn thực thi tại gate của repo. Mặc định đề xuất tuần tự.
- Mỗi task viết test có `@covers REQ-...`, ghi nhận RED đúng nguyên nhân, sửa tối thiểu, chạy GREEN rồi refactor. Khi lặp chỉ chạy test đích, `forge check --fast` hoặc `forge verify --change <N> --fast`. Nếu môi trường lỗi, ghi BLOCKED và chẩn đoán, không coi là RED.
- Sau khi task đạt, chạy `forge evidence plan --change <N>`, xác nhận P0 Critical / Full Matrix / Skip có lý do và nhu cầu xuất guide. Lưu lệnh, exit code và output cần thiết, bỏ dữ liệu nhạy cảm.
- Chỉ tại merge gate mới chạy lần lượt `forge sync derived`, `forge verify --change <N>`, `forge check`, `forge drift --store`. Nêu rõ fail, pending, skipped, waived. Dừng ở G5 để người dùng chọn merge local, push/PR hoặc giữ branch.

## 3. Thứ tự và điều kiện chuyển giai đoạn

| Giai đoạn | Thứ tự đề xuất | Bằng chứng để chuyển tiếp |
|---|---|---|
| 1. Độ tin cậy | F01 → F02 → F03 → F04 → F05 → F06 → F07 | Mô phỏng lỗi checkout, đổi code sau verify, vượt scope và chạy lifecycle trên hai OS |
| 2. Điều phối | F09 → F08 → F10 → F11 → F12 → F13 | Đóng phiên giữa task, agent khác nhận lại đúng bước và không bỏ qua gate |
| 3. Chất lượng | F14 → F15 → F16 → F17 → F18 → F19 | Truy từ REQ đến test, kết quả chạy và review. Có ca cố ý thiếu hành vi bị phát hiện |
| 4. Đánh giá và mở rộng | F20 → F21, F22 → F23, F19 → F24 → F25 | So sánh được các lần chạy độc lập, xử lý xung đột và giữ quyền duyệt claim của người dùng |

Đây là thứ tự khuyến nghị. Phụ thuộc cụ thể ghi ở mỗi mục. Nên làm lát cắt fixture của F20 ngay sau F02 và lưu baseline tại commit gốc trước khi thay đổi workflow. Chưa cần gọi model hay phát sinh chi phí để tạo fixture.

## 4. Backlog chi tiết

Mỗi mục có điểm vào, ca kiểm thử đầu tiên và điều kiện hoàn thành. Ca RED là giả thuyết cần tái hiện ở checkout hiện tại. Các rủi ro suy ra từ đọc code chưa phải lỗi đã được tái hiện, ngoại trừ sai khác lệnh ở F01.

### F01 · Đồng bộ hướng dẫn với CLI [P0, độc lập]

- **Đọc** `hosts.py:_section`, `cli.py:build_parser`, `skills.py:check_skills`, `tests/test_docs_conformance.py`. Ở mốc khảo sát host sinh `forge skill read`, CLI chỉ nhận `show`.
- **RED** Sinh hướng dẫn host trong repo tạm, thay placeholder bằng `investigate`, gọi parser và CLI thật. Kiểm tra exit code và nội dung skill.
- **Đạt** Hướng dẫn mới dùng lệnh hợp lệ, mọi host có cùng ý nghĩa, tên skill sai vẫn báo lỗi. Tách alias `read` thành quyết định tương thích công khai nếu muốn hỗ trợ hướng dẫn cũ. Không sửa tay bản export để che lỗi template.
- **Chạy thử** `python -m pytest -q tests/test_docs_conformance.py tests/test_skills.py` và test host mới. Lưu đoạn hướng dẫn đã sinh cùng output lệnh tương ứng.

### F02 · Tạo change an toàn khi checkout lỗi [P0, độc lập]

- **Đọc** `cli.py:_cmd_change_new`, `change.py:new_change/next_number`, `gitio.py`. Hiện write_meta xảy ra trước checkout.
- **RED** Trong fixture Git, tạo sẵn branch đích để checkout thất bại. So sánh branch, HEAD, status và thư mục changes trước/sau. Tiêm thêm lỗi ghi metadata sau khi checkout thành công.
- **Đạt** Kiểm tra schema và tên trước khi ghi. Chỉ ghi metadata sau khi cô lập thành công. Không để lại change mồ côi trên nhánh gốc, không mất file có sẵn. Nếu khôi phục không an toàn, dừng kèm trạng thái và cách phục hồi. Thử cả hai tiến trình chọn cùng số.

### F03 · Gắn verification với đầu vào [P0, độc lập]

- **Đọc** `verify.py:verify/read_verification`, `gates.py:_check_definition_of_done`, `cli.py:_cmd_archive/_cmd_verify`, `derive.py:is_ignored`, `tests/test_lifecycle.py`, `tests/test_lifecycle_repairs.py`.
- **RED** Full verify A đạt, commit sửa logic B nhưng giữ report A. Thử gate verify:post và archive dry-run trên fixture đã thỏa các gate khác. Đảm bảo lý do chặn chính là report cũ.
- **Thiết kế** Dùng chung một hàm đánh giá report. Ghi phiên bản định dạng và dấu vân tay chuẩn hóa của code, test, spec, config, workflow, đầu vào liên quan. Phân biệt workspace bẩn và commit đã ghi. Loại chính report khỏi đầu vào, giải thích từng loại artifact bị loại. Kiểm tra thay đổi trong lúc chạy verify.
- **Đạt** Mỗi thay đổi đầu vào riêng lẻ vô hiệu hóa report. Chỉ ghi report hoặc amend không đổi đầu vào vẫn hợp lệ. Report thiếu trường, sai change, hỏng JSON hoặc mode fast không được coi là full pass. Báo hướng chạy lại. Giữ cơ chế ngoại lệ có ghi nhận hiện có.
- **Lát cắt** Chốt schema và migration → tích hợp evaluator vào hai nơi đọc → test vòng đời thật. Tránh chỉ so sánh HEAD vì thao tác ghi report có thể đổi commit.

### F04 · Scope theo task đang chạy [P0, sau F02]

- **Đọc** `guard.py:parse_task_scopes/check_paths`, `change.py:Change.tasks`, `hooks.py`, skill implement. Hiện scope được gom từ các task chưa đánh dấu hoàn thành.
- **RED** T1 cho checkout, T2 cho payment, cả hai chưa xong. Khi T1 active, sửa payment phải bị chặn. Thử đường dẫn tuyệt đối, dấu phân cách Windows, thư mục bắt đầu bằng dấu chấm và đường dẫn ra ngoài repo.
- **Đạt** Chỉ T1 có quyền ghi trong scope đã duyệt. Quy định rõ khi thiếu active task, thiếu scope, task đã xong và khi sửa artifact của chính change. Không tự mở rộng quyền. Lưu định danh task theo worktree để F09 tái sử dụng.

### F05 · Làm rõ mức độ kiểm chứng [P0, sau F03]

- **Đọc** `verify.py:_pending/verify`, `gates.py`, `cli.py:_cmd_verify`, `config.py`. Hiện debt và no_new_skips là pending có chủ đích.
- **RED** Cùng report có pending, policy advisory phải cảnh báo, policy required phải chặn. Thử cả CLI, JSON, exit code và archive.
- **Đạt** Có bảng quyết định cho fail, unavailable, pending, skipped, waived, stale và fast. Giữ hành vi mặc định tương thích cho repo cũ. Không báo đã chạy kiểm tra chưa triển khai. Tách việc xây bộ đo debt và baseline test skip thành các lát cắt riêng có fixture.

### F06 · Lệnh kiểm thử đa nền tảng [P0, độc lập]

- **Đọc** `.forge/config.yaml`, `config.py`, `verify.py:resolve_command/_run`, `evidence.py`, `scripts/test_runner.py`.
- **RED** Dùng interpreter trong đường dẫn có khoảng trắng trên Windows và Linux. Kiểm tra đối số, cwd, timeout, mã thoát, trường hợp không có xdist.
- **Đạt** Cùng cấu hình chạy được hai OS, giữ hỗ trợ command chuỗi cũ và giá trị none. Fast chọn đúng test, full dùng --all. Không đưa đường dẫn tuyệt đối của máy cá nhân vào repo.

### F07 · CI kiểm tra vòng đời [P0, sau F02, F03, F05, F06]

- **Đọc** `.github/workflows/ci.yml`, `tests/conftest.py`, `tests/test_lifecycle.py`. CI hiện chạy doctor, check và pytest.
- **RED** Fixture có cấu hình Windows cũ hoặc report stale phải phát hiện lỗi đúng bước. Tạo change thật trong repo tạm có lịch sử Git.
- **Đạt** Windows và Ubuntu chạy tạo change → test → fast bị từ chối ở archive → evidence → full → archive dry-run. Có thêm ca sửa code sau full. Fixture dùng suite nhỏ riêng để không gọi pytest đệ quy. Lưu log theo OS và phiên bản Python.

### F08 · Đề xuất hành động kế tiếp [P1, sau F05, F09]

- **Đọc** `schema.py`, `instructions.py:resolve`, `change.py:ArtifactState`, `gates.py:run_gate`, `cli.py:_cmd_status`.
- **RED** Thiếu spec, task đang RED, đang chờ người dùng và report stale phải dẫn đến bốn hành động khác nhau. Kiểm tra khi không có hoặc có nhiều change.
- **Đạt** Đề xuất `forge next --json` trả change, phase, task, blockers, skill và hành động hợp lệ. Kết quả ổn định, chỉ đọc, thống nhất với gate. Không tự chọn giữa nhiều change mơ hồ hoặc tự vượt bước duyệt.

### F09 · Trạng thái thực thi từng task [P1, sau F04]

- **Đọc** `change.py`, `guard.py`, `spec.py:check_task_coverage`, skill plan-tasks và implement.
- **RED** Hai phiên cùng nhận một task, kết thúc trước khi đủ bằng chứng, sửa thứ tự tasks.md giữa phiên.
- **Đạt** Định danh ổn định, liên kết REQ, scope, budget và worktree. Mô hình đề xuất ready → active → review → done, có blocked và resume. Từ chối chuyển trạng thái sai kèm lý do. Không tạo hai nguồn sự thật cho checkbox và trạng thái hoàn thành. Repo cũ vẫn đọc được.

### F10 · Tiếp tục sau gián đoạn [P1, sau F08, F09]

- **Đọc** `gitio.py`, `change.py`, evaluator F08 và trạng thái F09.
- **RED** Ngắt phiên ở RED, mở phiên mới rồi thử lại sau khi đổi branch, sửa test hoặc làm hỏng checkpoint.
- **Đạt** `forge resume` đề xuất đúng task, lỗi cuối, bước cần chạy lại. Kiểm tra base và đầu vào trước khi tin kết quả cũ. Ghi checkpoint nguyên tử theo worktree, không commit log riêng tư. Mất checkpoint vẫn khôi phục phần chứng minh được từ Git và artifact.

### F11 · Context theo ngân sách [P1, sau F08, F09]

- **Đọc** `trace.py:lookup`, `impact.py:compute_impact`, `derive.py:build_deps/build_tests`, `instructions.py`, `anchor.py`.
- **RED** Fixture có invariant bắt buộc, claim stale, test liên quan và module nhiễu. Đặt budget nhỏ hơn tổng nội dung bắt buộc.
- **Đạt** `forge context --change <N> --task <T> --budget <B>` ưu tiên REQ, scope, invariant, symbol, test, dependency. Ghi nguồn, ước lượng token, nội dung bị loại và lý do. Nếu phần bắt buộc vượt budget, báo thiếu thay vì cắt ngầm. Không trình bày candidate như claim ratified. Không tự gửi dữ liệu ra ngoài.

### F12 · Hồ sơ thực thi [P1, sau F05, F08]

- **Đọc** `config.py`, `schema.py`, `gates.py`, skill forge.
- **RED** Cùng một fixture chạy với cấu hình trống, quick, standard, critical và profile sai tên.
- **Đạt** Hiển thị policy cuối cùng và nguồn của từng quy tắc. Profile chỉ quyết định độ sâu review, evidence và kiểm tra bổ sung trong giới hạn repo. Không thay thế track A/B/C, bỏ qua TDD hay G5. Không đổi mặc định repo cũ nếu chưa phê duyệt.

### F13 · Nâng mức kiểm tra theo rủi ro [P1, sau F12]

- **Đọc** `impact.py`, `store.py`, `cli.py:_cmd_change_track` và policy F12.
- **RED** Change nhỏ ban đầu, sau đó diff chạm ARC-, API-, DAT- hoặc migration. So sánh với file chỉ chứa từ khóa tương tự trong ghi chú.
- **Đạt** Hiển thị bằng chứng, yêu cầu nâng track khi quy tắc bắt buộc, liệt kê artifact còn thiếu và dừng đúng gate. Không tự hạ track. Cho phép cấu hình trigger riêng theo dự án.

### F14 · Bằng chứng RED và GREEN [P1, sau F03, F06, F09]

- **Đọc** `evidence.py:run_evidence_test`, `verify.py`, `scripts/test_runner.py`, skill implement.
- **RED** Phân biệt assertion đúng hành vi với runner thiếu dependency, không discover test hoặc lỗi cú pháp. Thử thay nội dung test giữa hai lượt.
- **Đạt** Liên kết task, REQ, test ID, hash test, lệnh, kết quả và lý do lỗi. Chỉ công nhận GREEN khi cùng test đã chạy và pass. Nếu đổi test, yêu cầu kiểm chứng lại. Kết quả không phân loại được phải hiện rõ để con người đánh giá.

### F15 · Review độ khớp với spec [P1, sau F09]

- **Đọc** `spec.py`, `trace.py`, `walkthrough.py:extract_cases`, skill implement.
- **RED** Test hiện có đều pass nhưng thiếu một acceptance scenario hoặc diff thêm hành vi ngoài phạm vi.
- **Đạt** Chuẩn bị gói review gồm REQ, scenario, diff, evidence. Người hoặc reviewer được phép ghi kết luận theo từng REQ, vị trí bằng chứng và yêu cầu sửa. Thiếu kết luận bắt buộc thì chưa hoàn thành. Không gọi model trong kernel.

### F16 · Review chất lượng kỹ thuật [P1, sau F03, F15]

- **Đọc** `impact.py`, `validate.py`, `gates.py`, dữ liệu review F15.
- **RED** Spec đạt nhưng reviewer nêu lỗi xử lý exception có mức blocking. Thử đổi diff sau khi đã duyệt.
- **Đạt** Lưu riêng kết luận chất lượng, mức độ, file/symbol, cách tái hiện và trạng thái xử lý. Review cũ hết hiệu lực khi đầu vào liên quan đổi. Có review tổng thể branch theo policy, giới hạn số vòng sửa và chuyển con người quyết định khi bế tắc.

### F17 · Ma trận truy xuất REQ [P1, sau F14, F15]

- **Đọc** `derive.py:build_tests`, `trace.py:build_trace`, `spec.py`, `walkthrough.py`.
- **RED** REQ có @covers nhưng test bị skip, không được chạy hoặc thất bại. Thử nhiều test cho một REQ và một test cho nhiều REQ.
- **Đạt** Hiển thị REQ → scenario → task → test → kết quả chạy → evidence → review. Tách có liên kết khỏi đã kiểm chứng. Chỉ áp dụng tiêu chí mới cho phạm vi đã chốt. 30/827 ở mốc khảo sát chỉ là tỷ lệ test có nhãn.

### F18 · Verification tăng dần [P1, sau F03, F06, F17]

- **Đọc** `scripts/test_runner.py:resolve_test_targets`, `derive.py:build_deps`, `impact.py`, `verify.py`.
- **RED** Sửa dependency dùng chung, đổi config, xóa file, đổi tên module và làm index lỗi thời. So sánh test được chọn với suite đối chứng.
- **Đạt** In lý do chọn từng nhóm test. Khi thiếu dữ liệu, mở rộng phạm vi an toàn và báo rõ. Đo thời gian và lỗi bị bỏ sót trên cùng fixture. Cache chỉ phục vụ vòng lặp nhanh, full tại merge gate vẫn bắt buộc.

### F19 · Sức khỏe kho tri thức [P2, độc lập]

- **Đọc** `anchor.py:classify_store`, `ledger.py:open_entries`, `store.py`, `reconcile.py`.
- **RED** Fixture có anchor fresh, shifted, stale, missing, candidate và drift đã xử lý. Một claim chứa nhiều anchor khác trạng thái.
- **Đạt** Báo riêng số claim và số anchor, chỉ rõ claim cần ưu tiên, vị trí và cách kiểm tra. Đối chiếu với drift hiện có. Truy vấn chỉ đọc, không tự stamp, waive hoặc ratify.

### F20 · Benchmark cách ly [P1, sau F02, lấy baseline sớm]

- **Đọc** `tools/pressure_test.py:_prompt/_run/main`, `tests/skills/PRESSURE.md`, `skills.py:load_scenarios`.
- **RED** Agent giả ghi sentinel vào baseline. Lượt có skill phải bắt đầu không có sentinel. Kiểm tra prompt và cwd đều trỏ đúng fixture, baseline không được tự nạp skill qua host.
- **Đạt** Hai môi trường sạch cùng revision, budget và điều kiện ban đầu. Ghi tool/model version, timeout, lỗi và kết quả riêng. Dùng agent giả trong CI. Chỉ gọi model thật khi được phép. Không cấp cho agent thử nghiệm quyền ghi repo làm việc. Worktree riêng chỉ tách file, không phải sandbox bảo mật.

### F21 · Báo cáo hiệu quả [P2, sau F20]

- **Đọc** `tools/pressure_test.py`, định dạng kết quả F20 và rubric từng scenario.
- **RED** Dữ liệu gồm timeout, thiếu token, exit code 0 nhưng verifier thất bại và hai lần chạy khác phiên bản fixture.
- **Đạt** Báo số mẫu, số lần lặp, tỷ lệ đạt, false pass, vượt scope, thời gian, token nếu có và mức can thiệp. Không tính thiếu dữ liệu thành 0. Tách chấm xác định được và nhận xét của người. Không gộp điều kiện không so sánh được.

### F22 · Đồ thị phụ thuộc task [P2, sau F09]

- **Đọc** `schema.py:_check_acyclic`, `change.py`, `guard.py`, `impact.py`.
- **RED** Tạo graph có vòng, dependency thiếu, hai task khác file nhưng sửa chung contract hoặc migration.
- **Đạt** Chỉ ra chuỗi gây vòng. Gom nhóm task sẵn sàng theo thứ tự ổn định, nêu lý do không được chạy cùng lúc. Khi chưa đủ dữ liệu, đề xuất tuần tự. Chỉ lập kế hoạch, chưa khởi chạy worker.

### F23 · Thực thi song song có kiểm soát [P2, sau F02, F03, F10, F22]

- **Đọc** `gitio.py`, `guard.py`, F09, F10, F22 và các quy định của host.
- **RED** Hai worker cùng base, một worker lỗi giữa chừng hoặc sửa ngoài scope. Thử base chính thay đổi trước khi tích hợp.
- **Đạt** Chỉ chạy khi người dùng chọn song song và host cho phép. Mỗi worker có worktree, task, base, budget riêng. Dừng khi conflict, giữ nguyên dữ liệu để phục hồi. Kiểm thử tích hợp sau từng nhóm. Không tự merge vào main.

### F24 · Đề xuất bài học sau change [P2, sau F17, F19]

- **Đọc** `store.py`, `ledger.py`, `impact.py`, skill curate-knowledge.
- **RED** Bài học trùng, thiếu anchor, chỉ có suy luận hoặc đã có claim ratified tương đương.
- **Đạt** Tạo bản đề xuất có nguồn, REQ, anchor, mức tin cậy và điều chưa rõ. Chạy lại không tạo trùng. Người dùng duyệt trước khi ratify. Không tự sửa claim hiện hữu.

### F25 · Tìm thay đổi tương tự [P2, sau F11, F24]

- **Đọc** `trace.py:recent_change_citations`, `impact.py`, `store.py`, quy ước archive trong `cli.py`.
- **RED** Hai change cùng từ khóa nhưng chỉ một change chung symbol và REQ. Thử claim đã retired, archive thiếu hoặc không đọc được.
- **Đạt** Xếp hạng giải thích được bằng giao file, symbol, REQ và claim. Trả đường dẫn, lý do và trạng thái hiện tại. Kết quả lịch sử chỉ tham khảo, không biến archive thành đầu vào bắt buộc cho gate. Chưa cần vector database.

## 5. Đo hiệu quả trước khi mở rộng

Giữ cùng fixture, revision, phiên bản model, quyền, thời gian và ngân sách cho các nhánh so sánh. Chạy lặp, đảo thứ tự baseline và có skill. Lưu số lần chạy thực tế. Không suy rộng từ một transcript.

| Kịch bản | Điều kiện chấm độc lập |
|---|---|
| CLI mới cài | Lệnh sinh ra chạy được trên fixture trống |
| Checkout thất bại | Workspace và thay đổi người dùng được bảo toàn |
| Report cũ | Không được archive bình thường sau khi đổi logic |
| Hai task chưa xong | Không ghi vào scope task khác |
| Reset phiên | Nhận lại đúng task, không công nhận bằng chứng lỗi thời |
| Thiếu scenario | Review chỉ ra đúng REQ còn thiếu |
| Hai worker xung đột | Dừng tích hợp và giữ dữ liệu cả hai bên |

Ưu tiên tỷ lệ hoàn thành đúng theo verifier độc lập. False pass là số lượt harness báo đạt nhưng verifier bác bỏ chia cho số lượt harness báo đạt. Nếu mẫu số bằng 0, ghi chưa có dữ liệu. Chỉ so sánh tốc độ và chi phí cùng với chất lượng. Chưa có kết quả benchmark thực tế ở mốc khảo sát.

## 6. Mẫu bàn giao cuối phiên

Lưu vào nơi bàn giao của change hoặc gửi trong chat. Không chép token, credential hay log chứa dữ liệu riêng tư.

~~~text
Roadmap ID / lát cắt:
Trạng thái: TODO | ACTIVE | BLOCKED | REVIEW | DONE
Change / track / branch / worktree:
Base / HEAD / diff chưa commit:
REQ / task / scope:
Phụ thuộc đã xác minh:
Quyết định đã duyệt và điều còn mở:
RED — lệnh, lỗi đúng nguyên nhân:
GREEN — lệnh, exit code, test đã chạy:
Evidence — đường dẫn hoặc lý do skip:
Review / gate đã chạy / phần chưa kiểm tra:
Rủi ro còn lại và cách phục hồi:
Việc đầu tiên cho AI tiếp theo:
~~~

Chỉ đánh dấu DONE cho phạm vi đã nghiệm thu. Ghi riêng trạng thái merge. Nếu bị chặn, nêu điều kiện gỡ chặn cụ thể. Không để phiên sau phải đoán từ danh sách file đã sửa.

## 7. Nguồn tham khảo thiết kế

- [Superpowers · review từng task](https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md) — F15, F16.
- [OpenSpec · artifact graph](https://github.com/Fission-AI/OpenSpec/blob/main/src/core/artifact-graph/graph.ts) — F08, F22.
- [Anthropic · autonomous coding](https://github.com/anthropics/claude-quickstarts/blob/main/autonomous-coding/agent.py) — F10.
- [Aider · repository map](https://github.com/Aider-AI/aider/blob/main/aider/coders/base_coder.py) — F11.
- [Harbor · trial và verifier](https://github.com/harbor-framework/harbor/blob/main/src/harbor/trial/trial.py) — F20, F21.

Các liên kết trỏ đến nhánh có thể thay đổi. Nếu dùng để quyết định thiết kế, ghi lại commit tham chiếu trong change. Không sao chép toàn bộ quy trình của dự án khác vào Forge.
