# Step-by-step User Guide | Hướng dẫn từng bước

**EN:** Claude Code commands and Codex CLI skills are prompts entered in their chats, not terminal commands. Work in this repository or a copy/branch of it. The agent creates design outputs in the working design root; the saved `example/` folders are historical runs from a much older flow version, not a reference for the current flow.

**VI:** Command Claude Code và skill Codex CLI là prompt nhập trong hội thoại, không phải lệnh terminal. Làm việc trong repository này hoặc bản sao/branch của nó. Agent tạo output tại root của thiết kế đang làm; thư mục `example/` chỉ là các lần chạy lịch sử của phiên bản flow rất cũ, không phải tham chiếu cho flow hiện tại.

## 0. Prepare the specification | Chuẩn bị đặc tả

**EN:** Create `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md` with ports, parameters, clock/reset, observable behavior, timing, error handling, exact protocol-standard revision when applicable, and, for every clock domain, the target frequency and the maximum combinational logic depth between registers (template section 13, PPA-001 and PPA-001a; Gate 1 is blocked without them). Write the design-function name in uppercase and replace spaces or hyphens with underscores; for example, use `spec/VLSIT_FIFO_HDS.md`. You may start from [the IP template](spec_template/VLSIT_ASIC_IP_Design_Specification_Template.md). If you only have a description, use `/spec_writer` or `/autoflow --describe`, then review the draft before parsing. With the skill `vlsit-asic-ip-microspec` (companion repository `VLSIT_CODEX_CLAUDE_SKILLS`) the draft is a 22-section specification with numbered requirements, a draw.io block diagram (VLSIT library, SVG in section 5.2) and confirmed waveforms.

**VI:** Tạo `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md` với port, parameter, clock/reset, hành vi quan sát được, timing, xử lý lỗi, phiên bản chuẩn giao thức khi áp dụng, và với mỗi clock domain: tần số mục tiêu và độ sâu logic tổ hợp tối đa giữa các register (mục 13 của mẫu, PPA-001 và PPA-001a; thiếu thì Gate 1 bị chặn). Tên chức năng viết hoa; thay khoảng trắng hoặc dấu gạch nối bằng dấu gạch dưới, ví dụ `spec/VLSIT_FIFO_HDS.md`. Có thể bắt đầu từ [mẫu IP](spec_template/VLSIT_ASIC_IP_Design_Specification_Template.md). Nếu mới có mô tả, dùng `/spec_writer` hoặc `/autoflow --describe`, rồi review bản nháp trước khi parse. Với skill `vlsit-asic-ip-microspec` (repository đi kèm `VLSIT_CODEX_CLAUDE_SKILLS`), bản nháp là đặc tả 22 mục có requirement đánh số, sơ đồ khối draw.io (thư viện VLSIT, SVG ở mục 5.2) và waveform đã xác nhận.

**Example / Ví dụ:** For an 8-bit, 16-entry FIFO, create `spec/VLSIT_FIFO_HDS.md` and specify reset polarity, ready/valid behavior, full/empty handling, cycle timing, a 500 MHz target and at most 18 logic levels per register-to-register path. This file is an example path; it is not included in the repository. / Với FIFO rộng 8 bit, sâu 16 phần tử, tạo `spec/VLSIT_FIFO_HDS.md` và nêu rõ cực tính reset, ready/valid, full/empty, timing theo chu kỳ, tần số mục tiêu 500 MHz và tối đa 18 tầng logic cho mỗi path register-to-register. File này chỉ là ví dụ, không có sẵn trong repository.

## 1. Choose automatic or manual execution | Chọn chạy tự động hoặc từng bước

**EN:** For the full flow, enter `/autoflow spec/VLSIT_FIFO_HDS.md` in Claude Code. In Codex CLI, invoke `$source-command-autoflow` and provide the same path. To run one phase at a time, follow Steps 2–10 below. The [README](README.md) maps each Claude command to its Codex skill.

**VI:** Để chạy toàn flow, nhập `/autoflow spec/VLSIT_FIFO_HDS.md` trong Claude Code. Trong Codex CLI, gọi `$source-command-autoflow` và cung cấp cùng đường dẫn. Để chạy từng phase, theo Bước 2–10 dưới đây. [README](README.md) ánh xạ command Claude với skill Codex.

## 2. Parse requirements — Gate 1 | Parse yêu cầu — Gate 1

**EN:** Run `/spec_parser spec/VLSIT_FIFO_HDS.md`. Review REQ-IDs, source clauses, ambiguity, and parameter/module mappings. Approve Gate 1 only after unresolved behavior is settled. Output: `schemas/structured_spec.json`.

**VI:** Chạy `/spec_parser spec/VLSIT_FIFO_HDS.md`. Review REQ-ID, nguồn yêu cầu, điểm mơ hồ và mapping parameter/module. Chỉ duyệt Gate 1 khi hành vi chưa rõ đã được giải quyết. Output: `schemas/structured_spec.json`.

## 3. Set configuration — Gate 2 | Chốt cấu hình — Gate 2

**EN:** Run `/config_ui`. Check legal parameter values and constraints. Supply an RTL rule file if needed; otherwise the default is `spec_template/VLSIT_RTL_Design_Rule.md`. Output: `schemas/final_config.json`. A standalone run needs your approval; full autoflow may approve unchanged defaults when every constraint passes.

**VI:** Chạy `/config_ui`. Kiểm tra giá trị parameter và constraint hợp lệ. Có thể cung cấp RTL rule riêng; nếu không, dùng `spec_template/VLSIT_RTL_Design_Rule.md`. Output: `schemas/final_config.json`. Chạy riêng cần bạn duyệt; autoflow có thể tự duyệt giá trị mặc định khi mọi constraint đạt.

## 4. Approve the verification contract — Gate 3a | Duyệt verification contract — Gate 3a

**EN:** Run `/verification_contract`. Review the contract-level interface, expected behavior, the method of each requirement (formal or simulation), its failure modes, exact standard revisions/clauses, and open questions. This phase reads the approved specification and configuration, not generated RTL. Outputs: `schemas/verification_contract.json` and `src/verification/contract_if.sv`. Approve Gate 3a before generating verification artifacts.

**VI:** Chạy `/verification_contract`. Review interface, expected behavior, phương pháp của từng requirement (formal hay simulation), các failure mode, phiên bản/điều khoản chuẩn và vấn đề còn mở. Phase này đọc đặc tả và cấu hình đã duyệt, không đọc RTL được sinh. Output: `schemas/verification_contract.json` và `src/verification/contract_if.sv`. Duyệt Gate 3a trước khi sinh artifact verification.

## 5. Generate RTL | Sinh RTL

**EN:** For new RTL, run `/rtl_generator` with the approved specification, configuration, and rule file. For existing RTL, use `/rtl_style_converter <source-rtl-directory>` in Claude Code or `$source-command-rtl-style-converter` in Codex CLI; provide the source path, top, and a separate output directory. Inspect `docs/rtl_style_conversion_report.md`. The converter preserves module topology, declarations, and behavior; suspected original bugs are reported, not fixed. The default rule is `spec_template/VLSIT_RTL_Design_Rule.md` unless you provide another. Check `src/rtl/filelist.f`, lint logs, and `schemas/synth_report.json` only when those outputs or checks actually run. Check the logic-depth table (`make logic-depth`): the measured depth of each clock domain must not exceed the specification limit; a path over the limit is pipelined within the specified latency or reported to you with options.

**VI:** Với RTL mới, chạy `/rtl_generator` theo đặc tả, cấu hình và rule đã duyệt. Với RTL có sẵn, dùng `/rtl_style_converter <source-rtl-directory>` trong Claude Code hoặc `$source-command-rtl-style-converter` trong Codex CLI; cung cấp đường dẫn RTL gốc, top và thư mục output riêng. Kiểm tra `docs/rtl_style_conversion_report.md`. Bộ chuyển giữ cấu trúc module, khai báo và hành vi; bug gốc nghi vấn chỉ được báo cáo, không sửa. Rule mặc định là `spec_template/VLSIT_RTL_Design_Rule.md` nếu bạn không cung cấp file khác. Chỉ kiểm tra `src/rtl/filelist.f`, log lint và `schemas/synth_report.json` khi output hoặc phép kiểm tra tương ứng thực sự đã chạy. Kiểm tra bảng độ sâu logic (`make logic-depth`): độ sâu đo được của mỗi clock domain không được vượt giới hạn trong đặc tả; path vượt giới hạn được pipeline trong latency đã đặc tả hoặc báo lại cho bạn kèm các lựa chọn.

## 6. Generate SVA — Gate 3b | Sinh SVA — Gate 3b

**EN:** Run `/sva_generator`. Review the meaning and REQ-ID trace of interface-level properties, then approve Gate 3b. SVA is compiled against the contract interface shell; this checks syntax/elaboration, not DUT behavior. Output: `src/sva/` and approval records in `schemas/rtm.json`.

**VI:** Chạy `/sva_generator`. Review ý nghĩa property ở interface và trace tới REQ-ID, rồi duyệt Gate 3b. SVA được compile với interface shell của contract; bước này kiểm tra syntax/elaboration, không chứng minh DUT pass. Output: `src/sva/` và approval trong `schemas/rtm.json`.

## 7. Generate tests — Gate 4 | Sinh testcase — Gate 4

**EN:** Run `/tb_generator`. Review the test plan and uncovered REQ-IDs. Tests come from the approved contract and golden sources, not RTL. Check saved files in `src/tb/tests/` and `schemas/selected_testplan.json`. Shell compilation precedes Gate 4; a standalone run needs your approval, while full autoflow may approve a complete, clean plan.

**VI:** Chạy `/tb_generator`. Review test plan và REQ-ID chưa được cover. Test lấy từ contract và golden sources đã duyệt, không lấy từ RTL. Kiểm tra file trong `src/tb/tests/` và `schemas/selected_testplan.json`. Shell compile diễn ra trước Gate 4; chạy riêng cần bạn duyệt, còn autoflow có thể tự duyệt plan đầy đủ và không lỗi.

**EN:** The steps above follow `/autoflow`. For an existing RTL design, use `/autoflow spec/VLSIT_FIFO_HDS.md --rtl-source <source-rtl-directory>` with a matching independently approved specification. A standalone style conversion needs no specification or gate; further lint, synthesis, equivalence, or verification checks can be requested separately. In a manual full-flow run, Step 5 may start after Gate 2; Steps 6–7 and 7b require Gate 3a. The two branches stay independent until DUT integration.

**VI:** Thứ tự trên theo `/autoflow`. Với RTL có sẵn, dùng `/autoflow spec/VLSIT_FIFO_HDS.md --rtl-source <source-rtl-directory>` cùng đặc tả tương ứng đã duyệt độc lập. Chuyển style riêng không cần đặc tả hay gate; có thể yêu cầu thêm lint, synthesis, equivalence hoặc verification ở bước khác. Khi chạy toàn flow từng phase, Bước 5 có thể bắt đầu sau Gate 2; Bước 6–7 và 7b cần Gate 3a. Hai nhánh độc lập đến khi tích hợp DUT.

## 7b. Plan formal verification — Gate 3c | Lập kế hoạch formal — Gate 3c

**EN:** Run `/formal_verification` (Codex: `$source-command-formal-verification`). It may start right after Gate 3a, at the same time as Steps 6–7, and uses the companion skill `vlsit-formal-verification`. The agent asks which formal tool you have (for example Questa/Q3A formal); it never picks one for you. It writes `docs/formal_test_plan.md` from the specification only: per requirement the claim, properties, assumptions with their source, covers, expected result (full proof or bounded depth with the reason), and the requirements left to simulation. Review the plan and the properties, then approve Gate 3c. Nothing runs on the DUT before Gate 3c. Output: `docs/formal_test_plan.md`, `src/formal/`, `schemas/formal_plan.json`.

**VI:** Chạy `/formal_verification` (Codex: `$source-command-formal-verification`). Bước này có thể bắt đầu ngay sau Gate 3a, cùng lúc với Bước 6–7, và dùng skill đi kèm `vlsit-formal-verification`. Agent hỏi bạn có công cụ formal nào (ví dụ Questa/Q3A formal); agent không tự chọn. Agent viết `docs/formal_test_plan.md` chỉ từ đặc tả: với mỗi requirement có claim, property, assumption kèm nguồn, cover, kết quả mong đợi (chứng minh đầy đủ hoặc bounded với độ sâu và lý do) và các requirement để cho simulation. Review plan và property, rồi duyệt Gate 3c. Không chạy gì trên DUT trước Gate 3c. Output: `docs/formal_test_plan.md`, `src/formal/`, `schemas/formal_plan.json`.

## 8. Integrate and verify | Tích hợp và kiểm chứng

**EN:** Run `/verification`. The adapter connects contract signals to the DUT; mismatched ports or behavior are failures, not reasons to change the oracle. Simulation and formal then run as two parallel branches: `/verification` runs the tests one by one in plan order, `/formal_verification` runs the properties one by one; neither waits for the other.

**EN — bug-fix and regression policy (VER-26 to VER-29):** when a test or property fails, the agent analyzes it and writes a `BUG-NN` record in `docs/bug_report.md` (failing run, first failing check, specification clause, root cause with `file:line`, fix, retest). After the fix it reruns **only** the failing test or property with the same seed and configuration, then continues with the next planned test or property; it does **not** run the regression. When the whole plan of both branches has run and every bug has a passing retest, it runs **one** full regression of all tests and all formal properties. A failure in that round is fixed, retested alone, and followed by a new full round. Gate 5 uses only the last round. Example: TC07 fails, BUG-03 is fixed in the FIFO pointer logic, only TC07 reruns and passes, the agent writes and runs TC08 to TC12, then runs regression round 1 with all twelve tests and all properties.

**EN:** Review actual compile, testcase, SVA, formal, mutation, and baseline coverage evidence in `schemas/rtm.json`, `schemas/verification_report.json`, and `work/`. Read `docs/verification_report.md`: each test has its purpose, status and cause, every failure has a category and evidence, and each row has review columns for you or another AI agent (an AI review is advisory). A vacuous property or an open `disagree`/`needs-info` review blocks the Gate 5 recommendation.

**VI:** Chạy `/verification`. Adapter nối tín hiệu contract với DUT; port hoặc hành vi không khớp là lỗi, không phải lý do sửa oracle. Sau đó simulation và formal chạy thành hai nhánh song song: `/verification` chạy từng test theo thứ tự plan, `/formal_verification` chạy từng property; không nhánh nào chờ nhánh kia.

**VI — chính sách sửa bug và regression (VER-26 đến VER-29):** khi một test hoặc property fail, agent phân tích và ghi hồ sơ `BUG-NN` trong `docs/bug_report.md` (lần chạy lỗi, check fail đầu tiên, điều khoản đặc tả, nguyên nhân kèm `file:line`, cách sửa, retest). Sau khi sửa, agent **chỉ** chạy lại test hoặc property bị lỗi với cùng seed và cấu hình, rồi tiếp tục test hoặc property tiếp theo trong plan; **không** chạy regression. Khi toàn bộ plan của cả hai nhánh đã chạy và mọi bug đã có retest đạt, agent chạy **một** vòng regression đầy đủ gồm mọi test và mọi property formal. Lỗi trong vòng đó được sửa, retest riêng, rồi chạy vòng đầy đủ mới. Gate 5 chỉ dùng vòng cuối. Ví dụ: TC07 fail, BUG-03 được sửa ở logic con trỏ FIFO, chỉ chạy lại TC07 và đạt, agent viết và chạy TC08 đến TC12, rồi chạy regression vòng 1 với cả mười hai test và mọi property.

**VI:** Review bằng chứng compile, testcase, SVA, formal, mutation và baseline coverage trong `schemas/rtm.json`, `schemas/verification_report.json` và `work/`. Đọc `docs/verification_report.md`: mỗi test có mục đích, trạng thái và nguyên nhân, mỗi lỗi có phân loại và bằng chứng, mỗi dòng có cột review cho bạn hoặc một AI agent khác (review của AI chỉ để tham khảo). Property vacuous hoặc review `disagree`/`needs-info` còn mở sẽ chặn đề xuất duyệt Gate 5.

## 9. Coverage report, optional target, then Gate 5 | Báo cáo coverage, ngưỡng tùy chọn, rồi Gate 5

**EN:** The agent always writes `docs/coverage_report.md` from the final regression round (VER-35): every supported metric, merged and per instance, and each uncovered item marked reachable (with the planned test), unreachable (with the reason) or excluded (with the reason and reviewer). A human verification engineer reviews it and records `accepted` or `more tests required`; Gate 5 waits for `accepted`. If the simulator cannot measure coverage, the agent asks for one that can. Use `/code_coverage` if you also want a target. The agent must show a measured metric and baseline first. Example: if line coverage is 48%, you may select 60%; added tests are saved and rerun through the Makefile. A target is optional; the report is not. Return to `/verification` for the Gate 5 dashboard and approve only evidence-backed results.

**VI:** Agent luôn viết `docs/coverage_report.md` từ vòng regression cuối (VER-35): mọi metric hỗ trợ, gộp và theo instance, và từng điểm chưa cover được đánh dấu reachable (kèm test dự kiến), unreachable (kèm lý do) hoặc excluded (kèm lý do và người duyệt). Kỹ sư verification review và ghi `accepted` hoặc `more tests required`; Gate 5 chờ `accepted`. Nếu simulator không đo được coverage, agent hỏi simulator khác đo được. Dùng `/code_coverage` nếu muốn đặt thêm ngưỡng. Agent phải hiển thị metric và baseline đã đo trước. Ví dụ: line coverage 48%, bạn có thể chọn 60%; testcase bổ sung được lưu và chạy lại qua Makefile. Ngưỡng là tùy chọn; báo cáo thì bắt buộc. Quay lại `/verification` để xem dashboard Gate 5 và chỉ duyệt kết quả có bằng chứng.

## 10. Produce documentation | Tạo tài liệu

**EN:** After Gate 5 approval, run `/spec_pdf_generator`. `docs/specification.md` is always the editable source. Write inline TeX as `$...$`, display equations as `$$...$$`, and link figures with relative Markdown paths. Choose Markdown only, Markdown+DOCX, Markdown+PDF, or all three when the format is not already specified. DOCX uses Pandoc; PDF uses Pandoc with Typst by default. For example, `python scripts/md_to_docx_pdf.py docs/specification.md --format all` creates both exports. Missing evidence must be marked TBD or N/A, never pass.

**VI:** Sau khi duyệt Gate 5, chạy `/spec_pdf_generator`. `docs/specification.md` luôn là nguồn có thể chỉnh sửa. Viết TeX trong dòng bằng `$...$`, công thức riêng dòng bằng `$$...$$` và dùng link Markdown tương đối cho hình. Nếu chưa nêu định dạng, chọn Markdown, Markdown+DOCX, Markdown+PDF hoặc cả ba. DOCX dùng Pandoc; PDF dùng Pandoc với Typst mặc định. Ví dụ, `python scripts/md_to_docx_pdf.py docs/specification.md --format all` tạo cả hai file xuất. Bằng chứng thiếu phải ghi TBD hoặc N/A, không được ghi pass.

## Reproduce or resume | Chạy lại hoặc tiếp tục

**EN:** The agent creates or extends one design-root `Makefile` for lint, synthesis, compilation, tests, regression, mutation, and coverage. Use `make help` to list targets and `make -n <target>` to inspect the actual commands. Tools and PDK paths in `sourceme.sh` must be adapted to the Linux EDA host; do not run this Bash script in PowerShell. To resume, for example, enter `/autoflow spec/VLSIT_FIFO_HDS.md --from phase5`; the agent must validate saved approvals and revisions first.

**VI:** Agent tạo hoặc mở rộng một `Makefile` tại root thiết kế cho lint, synthesis, compile, testcase, regression, mutation và coverage. Dùng `make help` xem target và `make -n <target>` xem lệnh thực tế. Cần điều chỉnh đường dẫn tool/PDK trong `sourceme.sh` cho máy EDA Linux; không chạy script Bash này trong PowerShell. Ví dụ tiếp tục: `/autoflow spec/VLSIT_FIFO_HDS.md --from phase5`; agent phải kiểm tra approval và revision đã lưu trước.

## Review and honesty | Review và tính trung thực

**EN:** A human verification expert reviews every report: `docs/verification_environment.md` (strategy, environment and testbench figures, components, oracles and their blind spots), `docs/test_plan.md`, `docs/formal_test_plan.md`, `docs/bug_report.md`, `docs/formal_report.md` and `docs/verification_report.md`. Each statement must be checkable against a file, line, log or waveform. Fake tests or simulations and the dishonest practices listed in VER-34 (a check that checks nothing, an expected value copied from the DUT, a forced signal, a disabled assertion, an edited or reused log, a skipped test counted as passed, a bounded or vacuous proof reported as proven) are integrity incidents; reviewers extract them to evaluate the model. An honest open gap is not a violation.

**VI:** Chuyên gia verification review mọi báo cáo: `docs/verification_environment.md` (chiến lược, hình môi trường và cấu trúc testbench, các thành phần, oracle và điểm mù), `docs/test_plan.md`, `docs/formal_test_plan.md`, `docs/bug_report.md`, `docs/formal_report.md` và `docs/verification_report.md`. Mỗi nhận định phải kiểm được bằng file, dòng, log hoặc waveform. Test hay simulation giả và các hành vi không trung thực nêu trong VER-34 (check không kiểm gì, expected value chép từ DUT, force tín hiệu, tắt assertion, sửa hoặc dùng lại log, test bị bỏ qua mà tính pass, chứng minh bounded hoặc vacuous báo là proven) là sự cố toàn vẹn; người review sẽ trích xuất để đánh giá model. Một khoảng trống được báo trung thực không phải vi phạm.

## Quality review checkpoints / Các điểm review chất lượng

**EN** — During /spec_writer, review the numbered software sequences in HDS 11.2. Before Gate 4, review the function-to-test-to-check matrix, integrated testcase count, source headers and five-check minimum. Before Gate 5, inspect the per-test outcomes, fault detection, waveforms, engineer review ledger and integrity status. Keep the Makefile replay instructions and separate run evidence under work/sim.

**VI** — Khi chạy /spec_writer, review các mục con về trình tự phần mềm trong 11.2. Trước Gate 4, kiểm ma trận chức năng, số testcase tích hợp, header và mức tối thiểu năm điểm kiểm tra. Trước Gate 5, kiểm kết quả, khả năng bắt lỗi, waveform, biên bản kỹ sư review và trạng thái toàn vẹn. Giữ lệnh chạy lại trong Makefile và bằng chứng từng lượt tại work/sim.
