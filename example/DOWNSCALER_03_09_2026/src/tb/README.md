# Downscaler testbench

**VI:** Chứa testbench SystemVerilog, BFM, file list và script chạy Icarus; các test case nằm trong tests. Kiểm tra log nếu cần xác nhận kết quả thực thi.

**EN:** Contains the SystemVerilog testbench, BFM, file lists, and an Icarus runner; individual test cases are in tests. Check execution logs to confirm results.

## Diagnostic replay / Chạy lại để chẩn đoán

From the example root, create a build directory and fresh trace directories. Set IVERILOG and VVP to the installed executables where needed. On Windows, include the simulator runtime libraries on PATH. / Từ gốc ví dụ, tạo thư mục build và thư mục trace mới cho từng lượt. Chỉ định IVERILOG và VVP khi cần. Trên Windows, thêm thư mục thư viện runtime vào PATH.

```text
make shell-compile RUN_DIR=<build-dir>
make compile RUN_DIR=<build-dir>
make regression RUN_DIR=<build-dir> TRACE_DIR=<fresh-regression-dir>
make test TC=TC-005 RUN_DIR=<build-dir> TRACE_DIR=<fresh-test-dir>
```

Each trace directory receives its own wave.vcd. Reuse of a directory containing that waveform is rejected. The diagnostic regression reports functional PASS, FAIL and UNCHECKED as separate counts. TC-008 is structural review, TC-009 requires static timing analysis, TC-010 is advisory latency measurement, and TC-011 adds no independent runtime evidence. Functional tests are reset individually. TC-005 and TC-010 are implemented in the top module for clock-edge sampling.

Mỗi thư mục trace có wave.vcd riêng. Runner từ chối ghi đè waveform đã có. Báo cáo tách PASS, FAIL và UNCHECKED. TC-008 cần review cấu trúc, TC-009 cần phân tích timing tĩnh, TC-010 chỉ đo latency và TC-011 không có phép kiểm tra runtime riêng. Các ca chức năng được reset riêng. TC-005 và TC-010 nằm trong module testbench top để lấy mẫu theo cạnh clock.

The archived selected test plan and verification report predate the current gate policy. Fresh diagnostic logs and waveforms do not authorize Gate 4 or Gate 5. / Test plan và report lưu trữ có trước rule hiện hành. Log và waveform chẩn đoán không cấp phê duyệt Gate 4 hoặc Gate 5.

## Integrated v2 review suite / Bộ kiểm tra tích hợp v2

Use make integrated-shell and make integrated-compile with the build directory, then make integrated-test TC=1 through TC=10 with a fresh TRACE_DIR for each case. See [the review index](../../docs/integrated_verification_review.md) for paired logs and waveforms. Contract and plan approval remain pending. / Dùng các target trên để biên dịch và chạy từng ca trong thư mục riêng. Xem bảng review để đối chiếu log và waveform baseline với lượt lỗi. Contract và test plan đang chờ duyệt.
