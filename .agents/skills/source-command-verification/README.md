# Verification skill

**VI:** Chạy simulation từng test theo plan (song song với formal), sau mỗi lần sửa bug chỉ chạy lại test lỗi, chạy một vòng regression đầy đủ khi xong plan, chạy mutation check khi công cụ sẵn có, đo code-coverage baseline trước Gate 5, rồi cập nhật RTM và verification report. Ngưỡng coverage là tùy chọn; mọi lệnh chạy qua Makefile của design.

**EN:** Runs simulation test by test in plan order (in parallel with formal), reruns only the failing test after each fix, runs one full regression when the plan is complete, runs mutation checks, measures code-coverage baseline before Gate 5, then updates the RTM and verification report. The coverage target is optional; all EDA run commands use the design Makefile.
