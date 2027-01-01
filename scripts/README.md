# Project scripts

**VI:**

- `md_to_docx_pdf.py` xuất Markdown có công thức TeX sang DOCX, PDF hoặc cả hai bằng Pandoc. PDF mặc định dùng Typst.
- `md_to_docx.py` và `md_to_pdf.py` là lệnh riêng cho từng định dạng. Cần cài Pandoc; để xuất PDF cần thêm PDF engine như Typst.
- `prepare_skill_context.py` lập chỉ mục artifact theo phase, không in nội dung file đầy đủ.
- `summarize_eda_log.py` trích các dòng chẩn đoán có số dòng và giới hạn output.
- `propose_skill_update.py` chỉ in đề xuất khi có lợi ích lớn, dùng chung cho nhiều thiết kế và có bằng chứng; script không sửa skill.
- `split_fsm_current_state.py` sao chép bộ RTL AXI2APB và tách state register của mỗi FSM thành process `always_ff` riêng.

Ví dụ:

```sh
python scripts/md_to_docx_pdf.py docs/specification.md --format all
python scripts/md_to_docx.py docs/specification.md docs/specification.docx --reference-doc docs/reference.docx
python scripts/md_to_pdf.py docs/specification.md docs/specification.pdf --pdf-engine typst
python scripts/prepare_skill_context.py --phase source-command-rtl-generator --root Result/DOWNSCALER_03_09_2026
python scripts/summarize_eda_log.py Result/DOWNSCALER_03_09_2026/src/rtl/synth_tt.log
python scripts/split_fsm_current_state.py common_rtl/006_AXI2APB_Bridge/rtl common_rtl/006_AXI2APB_Bridge/rtl_v2
```

**VI:** Các lệnh xuất không ghi đè file đã tồn tại nếu thiếu `--force`. Công thức dùng `$...$` hoặc `$$...$$`; đường dẫn hình tương đối được phân giải từ thư mục chứa file Markdown.

**EN:**

- `md_to_docx_pdf.py` exports Markdown with TeX math to DOCX, PDF, or both through Pandoc. PDF uses Typst by default.
- `md_to_docx.py` and `md_to_pdf.py` are single-format entry points. Pandoc is required; PDF also needs a PDF engine such as Typst.
- `prepare_skill_context.py` indexes artifacts for one workflow phase without printing full file contents.
- `summarize_eda_log.py` extracts line-numbered diagnostics with bounded output.
- `propose_skill_update.py` prints a proposal only for high-impact, cross-design improvements backed by evidence; it never edits a skill.
- `split_fsm_current_state.py` copies the AXI2APB RTL set and separates each FSM state register into its own `always_ff` process.

Example:

```sh
python scripts/md_to_docx_pdf.py docs/specification.md --format all
python scripts/md_to_docx.py docs/specification.md docs/specification.docx --reference-doc docs/reference.docx
python scripts/md_to_pdf.py docs/specification.md docs/specification.pdf --pdf-engine typst
python scripts/prepare_skill_context.py --phase source-command-rtl-generator --root Result/DOWNSCALER_03_09_2026
python scripts/summarize_eda_log.py Result/DOWNSCALER_03_09_2026/src/rtl/synth_tt.log
python scripts/split_fsm_current_state.py common_rtl/006_AXI2APB_Bridge/rtl common_rtl/006_AXI2APB_Bridge/rtl_v2
```

**EN:** Export commands refuse to replace existing files unless `--force` is supplied. Write math as `$...$` or `$$...$$`; relative image paths resolve from the Markdown file's directory.

## Gate 4 and Gate 5 evidence

Run these commands against the design root and keep the original tool logs. An exit status of zero confirms structural consistency of the records.

- Gate 4: python <flow-repo>/scripts/check_verification_gate.py gate4 --root <design-root>
- Reuse an approved Gate 4 baseline: python <flow-repo>/scripts/check_verification_gate.py gate4-approved --root <design-root>
- Gate 5 readiness: python <flow-repo>/scripts/check_verification_gate.py gate5 --root <design-root>
- Delivery: python <flow-repo>/scripts/check_verification_gate.py delivery --root <design-root>

In schemas/selected_testplan.json, use metadata.quality_policy_version = 2 and metadata.spec_path. Record baseline_inputs as a map of project-relative source paths to SHA-256 hashes, including the approved specification, final configuration and verification contract. The plan and contract carry the same primary_functions list. Each base entry in test_cases has tc_id, selected, test_type, file, source_sha256, req_ids, functions and checks. Each check records check_id, requirement, functions, trigger, expected, checker, deadline and failure. Combined cases identify interaction_check_id. Closure cases use the same evidence fields and unique IDs under coverage_closure.test_cases. The compile_check records status, exit_code, log_file, log_sha256, sources (selected testcase IDs to source hashes) and the same baseline_inputs. After Gate 4 approval, set metadata.gate_4_approved and save the checker output as metadata.approved_baseline_sha256.

At Gate 5 carry the approved baseline hash and quality policy version in the report metadata. metadata.dut_manifest points to a JSON map of DUT/build input paths to hashes and metadata.dut_sha256 is the manifest hash. Actual tool commands in the Makefile must preserve raw logs and emit a per-run JSON receipt with tc_id, run_id, source_sha256, exit_code, log_file and log_sha256. A baseline receipt also has dut_sha256, build_sha256, configuration, seed, waveforms (capture paths to hashes) and per-check checks (check_id, status, observations). A controlled negative receipt records termination = check_failure and failed_check_id, and binds the attempt to baseline_dut_sha256 and baseline_run_id. Use result.receipt and result.receipt_sha256 under sim_summary.tc_results for baseline receipts, and corresponding fields under testcase_quality.cases[].fault_evidence for negative receipts. Keep both raw logs. The testbench reports check activity during execution and the runner preserves the actual process exit status. Summaries cannot substitute for run receipts. Complete the quality, waveform and engineer review fields in the report schema.

New reports use metadata.quality_policy_version = 3 (VER-26 to VER-29 of spec_template/VLSIT_Verification_Rule.md). The report then also carries bug_fixes (one record per bug: bug_id, found_by, found_run_id, category, root_cause, fix, fixed_utc, retest_run_ids, retest_result, confirmed_round, ai_hypothesis, status) and regression_rounds (round, started_utc, finished_utc, tc_run_ids, property_run_ids, result, failures). For policy 3 the Gate 5 check also requires that the last regression round passed completely and ran exactly the planned testcases and formal properties, that every testcase baseline receipt comes from that round, that every bug is closed with a passing targeted retest that is not reused as regression evidence and was fixed before the round started, and that every formal property is proven or bounded with a depth, has a reached cover, comes from that round and ran after Gate 3c approval. For policy 3 it also requires code_coverage (VER-35) from that last round: status baseline_only or target_met, an existing report_file (docs/coverage_report.md), a metric table whose percentages match their counts, a reason for every unreachable or excluded item, and engineer_review.decision = accepted with reviewer and date; and every synth_sign_off.logic_depth entry measured and within its max_levels. Policy 2 reports keep the previous checks.

For new formal results, preserve the raw companion skill result file and set each selected property's `result_artifact` to its project-relative `path` and `sha256`. Record R-053 diagnostic IDs in `formal_summary.diagnostic_run_ids`. Gate 5 blocks diagnostic IDs in the selected evidence and blocks linked raw artifacts marked diagnostic even if a summary row claims proof. Historical artifacts without this link remain readable.

Save the readiness hash as metadata.approved_evidence_sha256 only upon explicit sign-off, then run delivery. The checker compares records, paths, hashes and counts. It cannot establish whether evidence was deliberately fabricated, a checker is semantically correct or a reviewer actually inspected a waveform. Before sign-off the engineer verifies the original logs, waveform content and reported scope. A current report is mandatory for delivery. Historical reports remain readable as archives.

When the approved HDS links a capability contract (R-093), include the linked
CSR JSON and its SHA-256 in Gate 4 `baseline_inputs` and the compile check's
matching baseline. At Gate 5 and delivery the checker uses the installed
companion `vlsit-rtl-generator` skill to validate the approved contract and, for
software-visible capabilities, `schemas/capability_results.json` (R-110). Gate 5
approval binds the hash of those measurements. Keep the raw simulator logs and
reproduction commands alongside the results.
