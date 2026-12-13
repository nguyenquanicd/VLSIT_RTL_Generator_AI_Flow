# VLSIT — AI-Assisted RTL Design & Verification Flow

**EN:** An AI-assisted RTL design and verification workflow based on engineering requirements and human review.

**VI:** Quy trình thiết kế và kiểm chứng RTL có hỗ trợ AI, dựa trên yêu cầu kỹ thuật và review của kỹ sư.

> **Status / Trạng thái:** Engineering prototype / Mẫu thử kỹ thuật · Claude Code prompts / Prompt Claude Code · Codex CLI skills / Skill Codex CLI · SystemVerilog RTL and verification / RTL SystemVerilog và verification

## Reference | Tài liệu tham khảo

[User guide / Hướng dẫn sử dụng — automatic and step-by-step / tự động và từng bước](guideline.md)

## Overview | Tổng quan

**EN:** VLSIT organizes work from hardware specification through requirements, configuration, RTL, assertions and testbench, verification, and documentation. Claude Code slash commands and Codex CLI skills guide the agent through the corresponding phases.

**VI:** VLSIT tổ chức quy trình từ đặc tả phần cứng, requirement, cấu hình, RTL, assertion và testbench, verification đến tài liệu. Slash command của Claude Code và skill của Codex CLI hướng dẫn agent thực hiện các phase tương ứng.

**EN:** The flow tracks requirements to specification/standard clauses, reviewed SVA, test cases, DUT results, and human sign-off using a Requirement Traceability Matrix (RTM). RTL generation and verification generation are separate branches that share an approved baseline.

**VI:** Flow truy vết requirement đến điều khoản specification/standard, SVA đã review, testcase, kết quả DUT và sign-off của kỹ sư bằng Requirement Traceability Matrix (RTM). RTL generator và verification generator là hai nhánh riêng dùng chung baseline đã duyệt.

**EN:** The repository contains agent prompts, an RTL rule template, JSON Schemas, helper scripts, diagrams, and saved historical examples. The common flow is described first; the historical examples appear at the end.

> **Important — EN:** The `example/` folders were run with a much older version of the flow and are not a basis for judging the current flow (see [Reference design examples](#reference-design-examples--ví-dụ-thiết-kế-tham-khảo)).
>
> **Quan trọng — VI:** Các thư mục `example/` được chạy bằng phiên bản flow rất cũ và không dùng để đánh giá flow hiện tại (xem [Ví dụ thiết kế tham khảo](#reference-design-examples--ví-dụ-thiết-kế-tham-khảo)).

**VI:** Repository chứa prompt cho agent, mẫu quy tắc RTL, JSON Schema, script hỗ trợ, sơ đồ và các ví dụ lịch sử đã lưu. Flow dùng chung được mô tả trước; ví dụ lịch sử nằm ở cuối README.

**EN — Language policy:** Codex skills, Claude commands, agent guidance, and schema descriptions use technical English. Documents and README files may present both English and Vietnamese.

**VI — Quy định ngôn ngữ:** Skill Codex, command Claude, hướng dẫn cho agent và mô tả schema dùng tiếng Anh kỹ thuật. Tài liệu và README có thể trình bày song ngữ Anh–Việt.

**EN — AI scope:** The project uses an LLM through Claude Code or Codex CLI. It does not contain model weights, a training or fine-tuning pipeline, a RAG system, or a standalone LLM API application. Model access and authentication are managed by the host environment.

**VI — Phạm vi AI:** Project dùng LLM thông qua Claude Code hoặc Codex CLI. Repository không chứa model weights, pipeline training/fine-tuning, hệ thống RAG hay ứng dụng LLM API độc lập. Môi trường chạy bên ngoài quản lý model và xác thực.

## Purpose | Mục đích

| EN | VI |
|---|---|
| Convert a hardware specification into identified requirements, a configuration, and an RTL design. | Chuyển đặc tả phần cứng thành requirement có định danh, cấu hình và thiết kế RTL. |
| Generate RTL from the approved specification and configuration; generate SVA and tests independently from the approved verification contract. | Sinh RTL từ đặc tả và cấu hình đã duyệt; sinh SVA và testcase độc lập từ verification contract đã duyệt. |
| Compare AI-generated artifacts with lint, synthesis, and simulation results. | Đối chiếu artifact do AI tạo với kết quả lint, synthesis và simulation. |
| Track missing evidence, verification gaps, and review status. | Theo dõi bằng chứng còn thiếu, verification gap và trạng thái review. |
| Preserve design runs for inspection and comparison. | Lưu các lần chạy thiết kế để kiểm tra và so sánh. |

**EN:** The project supports AI-assisted RTL engineering and IP prototyping. Saved reports describe their recorded runs; they do not replace reproducible regression, formal proof, static timing analysis (STA), or ASIC sign-off.

**VI:** Project hỗ trợ nghiên cứu AI-assisted RTL engineering và tạo IP prototype. Report lưu trong repository chỉ mô tả lần chạy tương ứng; chúng không thay thế regression tái lập, formal proof, static timing analysis (STA) hoặc ASIC sign-off.

## Architecture & Flow | Kiến trúc và flow

**EN:** The diagram shows the `/autoflow` sequence. Existing RTL may use the optional style converter in place of RTL generation. In a manual run, either RTL path may start after Gate 2 because neither consumes the verification contract.

**VI:** Sơ đồ thể hiện thứ tự của `/autoflow`. Với RTL có sẵn, có thể dùng bộ chuyển style thay cho bước sinh RTL. Khi chạy từng phase, cả hai nhánh RTL đều có thể bắt đầu sau Gate 2 vì không dùng verification contract.

~~~mermaid
flowchart TD
    U["Existing specification or design description<br/>Đặc tả có sẵn hoặc mô tả thiết kế"] --> S["Reviewed hardware specification<br/>Đặc tả phần cứng đã review"]
    U --> W["spec_writer, if needed"]
    W --> S
    S --> P[spec_parser]
    P --> R[structured_spec.json]
    R --> G1{"Gate 1: Spec review<br/>Review đặc tả"}
    G1 --> C[config_ui]
    C --> F["final_config.json / Gate 2"]
    F --> VC["verification_contract: spec/config/standards"]
    VC --> G3A{"Gate 3a: contract review<br/>Review verification baseline"}
    G3A --> R{"New or existing RTL?<br/>Sinh mới hay RTL có sẵn?"}
    R --> RTL["rtl_generator: new RTL"]
    R --> SC["rtl_style_converter: existing RTL"]
    G3A --> A["Verification branch: SVA + testbench + test plan"]
    G3A --> FP["formal_verification: formal plan + properties from spec<br/>Kế hoạch formal + property từ spec"]
    A --> G3B{"Gate 3b: Property review<br/>Review SVA"}
    A --> G4{"Gate 4: Test-plan review<br/>Review tests"}
    FP --> G3C{"Gate 3c: Formal plan review<br/>Review kế hoạch formal"}
    RTL --> I["DUT integration<br/>Tích hợp DUT"]
    SC --> I
    G3B --> I
    G4 --> I
    G3C --> I
    I --> VS["Simulation, test by test<br/>Simulation từng test"]
    I --> VF["Formal, property by property<br/>Formal từng property"]
    VS -. "bug: fix, rerun failing test only<br/>bug: sửa, chỉ chạy lại test lỗi" .-> VS
    VF -. "bug: fix, rerun failing property only<br/>bug: sửa, chỉ chạy lại property lỗi" .-> VF
    VS --> RG["One full regression round: all tests + all properties<br/>Một vòng regression đầy đủ"]
    VF --> RG
    RG -. "failure: fix, retest, new round<br/>lỗi: sửa, retest, vòng mới" .-> RG
    RG --> CC["code_coverage: measured baseline + optional target closure"]
    CC --> G5{"Gate 5: Verification review<br/>Review verification"}
    G5 --> D["spec_pdf_generator: Markdown + optional DOCX/PDF"]
~~~

### Architecture layers | Các lớp kiến trúc

| Layer / Lớp | Components / Thành phần | EN role | Vai trò |
|---|---|---|---|
| AI phase instructions / Hướng dẫn phase | .claude/commands/*.md, .agents/skills/*/SKILL.md | Guides Claude Code and Codex through phases, input checks, and review reports. | Hướng dẫn Claude Code và Codex qua các phase, kiểm tra đầu vào và báo cáo review. |
| Flow maintenance / Bảo trì flow | .claude/skills/rtl-flow-maintainer/, shared JSON Schemas | Maintains command authoring rules and artifact formats; it does not execute a design phase. | Bảo trì quy tắc biên soạn command và định dạng artifact; không chạy phase thiết kế. |
| Data and traceability / Dữ liệu và truy vết | JSON artifacts, JSON Schema, RTM | Stores requirements, configuration, mappings, and gate status. | Lưu requirement, cấu hình, mapping và trạng thái gate. |
| Design and execution / Thiết kế và thực thi | SystemVerilog, shell/Yosys scripts, EDA tools | Implements hardware and produces tool evidence. | Hiện thực phần cứng và tạo bằng chứng từ công cụ. |

**EN:** Slash commands and Codex skills are instructions for an agent, not shell programs or standalone workflow engines. Gate enforcement and artifact updates depend on the agent following those instructions; the repository has no unified orchestrator or validator that enforces the full flow. A phase reference such as /phase_name inside a Codex skill names a Claude source command; Codex reads and performs the matching skill directly.

**VI:** Slash command và Codex skill là hướng dẫn cho agent, không phải chương trình shell hay workflow engine độc lập. Việc thực thi gate và cập nhật artifact phụ thuộc vào agent làm đúng hướng dẫn; repository chưa có orchestrator hoặc validator thống nhất để cưỡng chế toàn bộ flow. Tham chiếu phase như /phase_name trong Codex skill là tên command Claude nguồn; Codex đọc và thực hiện skill tương ứng trực tiếp.

**EN:** In `/autoflow`, Gate 3a approves the spec/config/standard-based verification contract before the RTL and verification branches. `/rtl_generator` creates new RTL from the specification and configuration. `/rtl_style_converter` instead converts user-supplied RTL without changing its module topology or behavior and reports suspected original bugs separately. The verification branch consumes the approved contract and golden sources, not either RTL version. Final verification integrates the selected RTL as the DUT. `/autoflow` runs phases sequentially in one session, except that simulation (`/verification`) and formal (`/formal_verification`) run as two independent branches after DUT integration: concurrently when the agent can use background jobs or sub-agents, otherwise interleaved, never one waiting for the other. The repository has no separate scheduler.

**VI:** Trong `/autoflow`, Gate 3a duyệt verification contract dựa trên spec/config/standard trước nhánh RTL và verification. `/rtl_generator` sinh RTL mới từ đặc tả và cấu hình. `/rtl_style_converter` chuyển RTL do user cung cấp, giữ cấu trúc module và hành vi, đồng thời báo bug gốc nghi vấn riêng. Nhánh verification dùng contract và nguồn chuẩn đã duyệt, không dùng phiên bản RTL nào để tạo expected behavior. Verification cuối tích hợp RTL được chọn làm DUT. `/autoflow` chạy tuần tự trong một session, trừ simulation (`/verification`) và formal (`/formal_verification`) chạy thành hai nhánh độc lập sau khi tích hợp DUT: chạy đồng thời khi agent dùng được background job hoặc sub-agent, nếu không thì xen kẽ, không nhánh nào chờ nhánh kia. Repository không có scheduler riêng.

## Repository structure | Cấu trúc repository

~~~text
VLSIT_RTL_Generator_AI_Model/
├── .claude/commands/         # Claude Code prompts / Prompt cho Claude Code
├── .claude/skills/           # Claude Code maintenance skill and schemas / Skill bảo trì và schema
├── .agents/skills/           # Codex CLI skills / Skill cho Codex CLI
├── agent_structure/          # Flow diagrams / Sơ đồ flow
├── common_rtl/               # Reusable RTL IP library / Thư viện RTL IP dùng lại
├── example/                  # OLD-version historical runs, not for evaluating the flow / Lần chạy lịch sử bằng phiên bản cũ, không dùng đánh giá flow
├── scripts/                  # Helper scripts / Script hỗ trợ
├── spec_template/            # IP, CSR, and RTL-rule templates / Mẫu spec IP, CSR và rule RTL
├── guideline.md              # Step-by-step user guide / Hướng dẫn từng bước
└── sourceme.sh               # Linux EDA environment setup / Thiết lập môi trường EDA Linux
~~~

**EN:** Project folders include short bilingual READMEs. The `example/` folders contain historical artifacts from a much older flow version (before the verification contract); they are not the required output tree, not evidence for a new run, and not a basis for evaluating the current flow. The default RTL rule is `spec_template/VLSIT_RTL_Design_Rule.md` when the user supplies none.

**VI:** Các thư mục project có README song ngữ ngắn. Thư mục `example/` chứa artifact lịch sử từ một phiên bản flow rất cũ (trước verification contract); chúng không phải cây output bắt buộc, không phải bằng chứng cho lần chạy mới và không dùng để đánh giá flow hiện tại. RTL rule mặc định là `spec_template/VLSIT_RTL_Design_Rule.md` khi người dùng không cung cấp file khác.

### Claude Code commands | Command Claude Code

| Command | EN purpose | Chức năng |
|---|---|---|
| /autoflow | Runs the gated flow across phases. | Điều phối flow qua các phase và gate review. |
| /spec_writer | Drafts an input specification from a design description; it always asks for the target frequency and the maximum combinational logic depth of every clock domain. | Soạn đặc tả đầu vào từ mô tả thiết kế; luôn hỏi tần số mục tiêu và độ sâu logic tổ hợp tối đa của mọi clock domain. |
| /spec_parser | Extracts requirements, IDs, ambiguity, and mappings. | Trích requirement, ID, ambiguity và mapping. |
| /config_ui | Selects parameters and checks configuration constraints. | Chọn parameter và kiểm tra ràng buộc cấu hình. |
| /verification_contract | Builds and reviews an RTL-independent interface and behavioral oracle from the specification, configuration, and exact standards. | Tạo và review interface cùng oracle độc lập RTL từ specification, cấu hình và chuẩn có revision cụ thể. |
| /rtl_generator | Generates RTL within the logic-depth limit of the specification (pipelining within the specified latency), runs lint and synthesis, and measures the logic depth per clock domain. | Sinh RTL trong giới hạn độ sâu logic của đặc tả (pipeline trong latency đã đặc tả), chạy lint, synthesis và đo độ sâu logic theo clock domain. |
| /rtl_style_converter | Converts existing RTL while preserving topology and behavior; reports incompatible rules and suspected bugs bilingually. | Chuyển RTL có sẵn, giữ cấu trúc và hành vi; báo rule xung đột và bug nghi vấn bằng hai ngôn ngữ. |
| /sva_generator | Generates interface-level assertions from the approved contract and compiles against its shell. | Sinh assertion tại interface từ contract đã duyệt và compile với shell. |
| /tb_generator | Builds saved tests and a plan from the contract without reading RTL. | Tạo testcase đã lưu và test plan từ contract, không đọc RTL. |
| /formal_verification | Plans formal verification from the specification only with the companion skill `vlsit-formal-verification`, gets Gate 3c approval, then runs the properties with the user's formal tool in parallel with simulation. | Lập kế hoạch formal chỉ từ đặc tả bằng skill đi kèm `vlsit-formal-verification`, chờ duyệt Gate 3c, rồi chạy property bằng công cụ formal của người dùng song song với simulation. |
| /verification | Integrates the DUT, runs simulation test by test, retests only the failing test after each fix, runs one full regression of all tests and formal properties when the plan is complete, checks vacuity and mutation, records baseline coverage when supported, and writes the reviewed environment, test-plan, bug and verification reports. | Tích hợp DUT, chạy simulation từng test, sau mỗi lần sửa bug chỉ chạy lại test lỗi, chạy một vòng regression đầy đủ (mọi test và property formal) khi xong plan, kiểm vacuity và mutation, ghi baseline coverage khi hỗ trợ, và viết các báo cáo môi trường, test plan, bug và verification có cột review. |
| /code_coverage | Always writes `docs/coverage_report.md` from the final regression round (every supported metric, every uncovered item analyzed) for a human engineer to accept; an optional target adds saved tests for reachable specification-based gaps. | Luôn viết `docs/coverage_report.md` từ vòng regression cuối (mọi metric hỗ trợ, phân tích từng điểm chưa cover) để kỹ sư duyệt; ngưỡng tùy chọn sẽ thêm testcase đã lưu cho gap có thể cover theo specification. |
| /spec_pdf_generator | Builds the final Markdown specification and optionally exports DOCX/PDF with Pandoc. | Tạo đặc tả Markdown cuối và tùy chọn xuất DOCX/PDF bằng Pandoc. |

**EN:** config_ui is an interactive command, not a separate GUI application. The testbench flow uses plain SystemVerilog, not UVM.

**VI:** config_ui là command tương tác, không phải ứng dụng GUI riêng. Flow testbench dùng SystemVerilog thuần, không dùng UVM.

### Codex CLI skills | Skill Codex CLI

**EN:** Invoke a project skill in Codex CLI with its skill name, and provide the specification or configuration path in the request when needed. Each skill maps to one Claude command.

**VI:** Gọi project skill trong Codex CLI bằng tên skill; khi cần, cung cấp đường dẫn spec hoặc cấu hình trong yêu cầu. Mỗi skill ánh xạ với một Claude command.

| Codex skill | Claude Code command |
|---|---|
| $source-command-autoflow | /autoflow |
| $source-command-spec-writer | /spec_writer |
| $source-command-spec-parser | /spec_parser |
| $source-command-config-ui | /config_ui |
| $source-command-verification-contract | /verification_contract |
| $source-command-rtl-generator | /rtl_generator |
| $source-command-rtl-style-converter | /rtl_style_converter |
| $source-command-sva-generator | /sva_generator |
| $source-command-tb-generator | /tb_generator |
| $source-command-formal-verification | /formal_verification |
| $source-command-verification | /verification |
| $source-command-code-coverage | /code_coverage |
| $source-command-spec-pdf-generator | /spec_pdf_generator |

**EN:** The Codex phase skills read the matching Claude commands and preserve their gates. The Claude `rtl-flow-maintainer` skill maintains command and schema references; it does not run a design phase. Adapt IP mappings, constraints, and tool paths for each design.

**VI:** Skill Codex đọc command Claude tương ứng và giữ các gate. Skill Claude `rtl-flow-maintainer` dùng để bảo trì command và schema, không chạy phase thiết kế. Điều chỉnh mapping IP, constraint và đường dẫn công cụ cho từng thiết kế.

**EN:** RTL lint/synthesis and all SVA/testbench compile, regression, mutation, and code-coverage runs use one documented Makefile at the design root. Every testcase is saved under `src/tb/tests/`, included in the selected test plan and file list, and runnable through a Make target. The coverage target is optional: the flow shows a measured baseline before asking for a threshold. RTL is the coverage target, while expected behavior still comes from the approved specification and protocol standard.

**VI:** Lint/synthesis RTL và mọi lệnh compile SVA/testbench, regression, mutation, code coverage dùng một Makefile có mô tả tại root của design. Mỗi testcase được lưu trong `src/tb/tests/`, thêm vào test plan và file list, rồi chạy lại qua Make target. Ngưỡng coverage là tùy chọn; flow phải hiển thị baseline đã đo trước khi hỏi ngưỡng. RTL là đối tượng đo coverage, còn expected behavior vẫn lấy từ specification và protocol standard đã duyệt.

### Gates & traceability | Gate và truy vết

The RTM links / RTM liên kết:

~~~text
REQ-ID → Specification/standard clause → Reviewed oracle/SVA/TC → DUT execution → Human sign-off
~~~

**EN:** Autoflow requires user review at Gate 1 (requirements), Gate 3a (verification contract), Gate 3b (properties), Gate 3c (formal plan, properties and assumptions), and Gate 5 (DUT verification). Gate 2 may be auto-approved only for unchanged specification defaults with all constraints passing. Gate 4 may be auto-approved only for a complete plan without unresolved issues after contract-shell compilation. Shell compilation is not a DUT pass.

**VI:** Autoflow cần người dùng review tại Gate 1 (requirement), Gate 3a (verification contract), Gate 3b (property), Gate 3c (kế hoạch, property và assumption formal) và Gate 5 (DUT verification). Gate 2 chỉ có thể tự duyệt khi giữ nguyên giá trị mặc định trong spec và mọi constraint đạt. Gate 4 chỉ có thể tự duyệt khi plan đầy đủ, không còn vấn đề mở và đã compile với contract shell. Shell compile không chứng minh DUT pass.

**EN:** Verification eligibility uses specification/standard traceability, reviewed oracle/SVA/TC evidence, DUT simulation, and mutation evidence under the current policy. RTL tag presence is not a sign-off condition. N/A is not evidence that mutation requirements passed.

**VI:** Điều kiện sign-off verification dùng truy vết specification/standard, oracle/SVA/TC đã review, DUT simulation và mutation evidence theo chính sách hiện tại. Tag RTL không phải điều kiện sign-off. N/A không chứng minh mutation đã đạt.

### Bug fixing, regression and review | Sửa bug, regression và review

**EN:** The same policy applies to simulation and formal verification (VER-26 to VER-29 in `spec_template/VLSIT_Verification_Rule.md`). After a bug is fixed, only the test or property that exposed it is rerun, with the same seed and configuration, to show the fix; the regression is not run. The flow then continues with the next planned test or property. When the whole plan has been written and run and every bug has a passing retest, one full regression of all tests and all formal properties runs. A failure in that round is fixed, retested alone, and followed by a new full round. Gate 5 uses only the last round, which must start after the last fix and pass completely; `scripts/check_verification_gate.py` checks this for quality policy 3.

**VI:** Cùng một chính sách áp dụng cho simulation và formal verification (VER-26 đến VER-29 trong `spec_template/VLSIT_Verification_Rule.md`). Sau khi sửa bug, chỉ chạy lại test hoặc property đã phát hiện bug, cùng seed và cấu hình, để chứng minh đã sửa; không chạy regression. Flow tiếp tục với test hoặc property tiếp theo trong plan. Khi toàn bộ plan đã được viết và chạy, và mọi bug đã có retest đạt, chạy một vòng regression đầy đủ gồm mọi test và mọi property formal. Lỗi trong vòng đó được sửa, retest riêng, rồi chạy vòng đầy đủ mới. Gate 5 chỉ dùng vòng cuối, vòng này phải bắt đầu sau lần sửa cuối và đạt hoàn toàn; `scripts/check_verification_gate.py` kiểm tra điều này với quality policy 3.

**EN:** A human verification expert reviews every document: the verification environment description with its figures (`docs/verification_environment.md`), the test plan (`docs/test_plan.md`), the formal plan (`docs/formal_test_plan.md`), the bug records (`docs/bug_report.md`) and the verification and formal reports (VER-30 to VER-33). Fake tests or simulations and any sign of dishonesty listed in VER-34 (checks that check nothing, expected values copied from the DUT, forced signals, disabled assertions, edited or reused logs, skipped tests counted as passed, bounded or vacuous proofs reported as proven) are integrity incidents; reviewers extract them to evaluate the model.

**EN:** Simulation always ends with a code-coverage report (`docs/coverage_report.md`, VER-35) measured on the final regression round: every metric the simulator supports, merged and per instance, and every uncovered item with its analysis. A human verification engineer decides whether the coverage level is accepted or more tests are needed; Gate 5 waits for that decision.

**VI:** Simulation luôn kết thúc bằng báo cáo code coverage (`docs/coverage_report.md`, VER-35) đo trên vòng regression cuối: mọi metric simulator hỗ trợ, gộp và theo từng instance, và từng điểm chưa cover kèm phân tích. Kỹ sư verification quyết định chấp nhận mức coverage hay cần thêm test; Gate 5 chờ quyết định này.

**EN:** Every specification states, per clock domain, the target frequency and the maximum combinational logic depth between registers (template section 13, PPA-001 and PPA-001a), so that long data paths do not prevent a high frequency. `/spec_parser` blocks Gate 1 without them, `/rtl_generator` pipelines long paths within the specified latency and measures the depth after synthesis (`make logic-depth`), and Gate 5 is blocked while a measured depth exceeds the limit. The depth check is an early estimate; it is not STA sign-off.

**VI:** Mọi đặc tả nêu, theo từng clock domain, tần số mục tiêu và độ sâu logic tổ hợp tối đa giữa các register (mục 13 của mẫu, PPA-001 và PPA-001a), để data path dài không làm thiết kế không đạt tần số cao. `/spec_parser` chặn Gate 1 nếu thiếu, `/rtl_generator` pipeline các path dài trong latency đã đặc tả và đo độ sâu sau synthesis (`make logic-depth`), và Gate 5 bị chặn khi độ sâu đo được vượt giới hạn. Kiểm tra độ sâu chỉ là ước lượng sớm, không phải STA sign-off.

**VI:** Chuyên gia verification review mọi tài liệu: mô tả môi trường verification kèm hình (`docs/verification_environment.md`), test plan (`docs/test_plan.md`), kế hoạch formal (`docs/formal_test_plan.md`), hồ sơ bug (`docs/bug_report.md`) và các báo cáo verification, formal (VER-30 đến VER-33). Test hay simulation giả và mọi dấu hiệu không trung thực nêu trong VER-34 (check không kiểm gì, expected value chép từ DUT, force tín hiệu, tắt assertion, sửa hoặc dùng lại log, test bị bỏ qua mà tính là pass, chứng minh bounded hoặc vacuous báo là proven) là sự cố toàn vẹn; người review sẽ trích xuất chúng để đánh giá hiệu năng model.

## Reusable RTL library and default rules | Thư viện RTL dùng lại và rule mặc định

**EN:** `common_rtl/` holds reusable ASIC RTL blocks together with their specifications (22-section VLSIT template), figures, waveforms, constraints and, where noted in each folder, testbenches and logs. It is separate from the autoflow output trees. Each design folder has its own `rtl/filelist.f`; shared wrappers and cell models are in `common_rtl/000_Common`. See [common_rtl/README.md](common_rtl/README.md) for the directory map, the FIFO and CRC comparisons, and the limits of the area estimates.

**VI:** `common_rtl/` chứa các khối RTL ASIC dùng lại cùng specification (mẫu 22 mục của VLSIT), hình vẽ, waveform, constraint và, nơi thư mục ghi rõ, testbench và log. Thư mục này tách khỏi cây output của autoflow. Mỗi thư mục thiết kế có `rtl/filelist.f` riêng; wrapper và mô hình cell dùng chung nằm ở `common_rtl/000_Common`. Xem [common_rtl/README.md](common_rtl/README.md) để biết bản đồ thư mục, so sánh FIFO và CRC, và giới hạn của các ước lượng diện tích.

| Folder / Thư mục | EN content | Nội dung |
|---|---|---|
| `000_Common` | Shared wrappers (reset synchronizer, tie-off, FIFO SRAM macros, synchronizer cells with a metastability model) and stand-in cell models | Wrapper dùng chung (reset synchronizer, tie-off, SRAM macro cho FIFO, synchronizer cell có mô hình metastability) và mô hình cell stand-in |
| `001_AsyncGrayFIFO` | FIFO for unrelated write/read clocks (Gray pointers, software reset, thresholds) | FIFO cho write/read clock độc lập (Gray pointer, software reset, threshold) |
| `002_SyncFIFO` | FIFO for related synchronous clocks, any depth, optional pointer retiming (specification, RTL, self-checking testbench) | FIFO cho clock đồng bộ có quan hệ, depth bất kỳ, tùy chọn retime pointer (specification, RTL, testbench tự kiểm) |
| `003_AsyncAXI4Bridge`, `004_AsyncAPBBridge` | Asynchronous AXI4 and APB (APB4/APB5) bridges across unrelated clocks | Bridge AXI4 và APB (APB4/APB5) bất đồng bộ giữa các clock độc lập |
| `003_CRC` | Five alternative CRC implementations | Năm phương án CRC thay thế nhau |
| `005_AHB2AXI_Bridge`, `006_AXI2APB_Bridge` | AHB-to-AXI and AXI4-to-APB4 bridges | Bridge AHB sang AXI và AXI4 sang APB4 |
| `007_AXI2TLUL_Bridge`, `008_APB2TLUL_Bridge` | AXI4-to-TL-UL and APB4-to-TL-UL bridges | Bridge AXI4 sang TL-UL và APB4 sang TL-UL |
| `009_HyperRAM_Controller` | AXI4 subordinate HyperRAM controller (specification and research in progress) | Bộ điều khiển HyperRAM với AXI4 subordinate (đang viết specification và research) |

**EN:** The status of each design differs (specification only, RTL with lint, RTL with simulation evidence); read the folder README or the specification section on open items before reuse. None of them includes timing closure, place-and-route or sign-off.

**VI:** Trạng thái từng thiết kế khác nhau (chỉ có specification, RTL kèm lint, RTL kèm bằng chứng mô phỏng); đọc README của thư mục hoặc mục open item trong specification trước khi tái sử dụng. Không thiết kế nào có timing closure, place-and-route hay sign-off.

**EN:** The default coding rules ([spec_template/VLSIT_RTL_Design_Rule.md](spec_template/VLSIT_RTL_Design_Rule.md)) define naming, file structure, and prohibited constructs P1 to P37. They include TYP-07/P31 (MSB-to-LSB dimension ordering), COM-09/COM-10/P32 (bitwise operators in value expressions and logical operators only in conditions), COM-11/P33 (at most four nested selection levels), COM-06/P34 (a function reads only its arguments; no task in design RTL), COM-12/P35 (every variable index stays in range in every configuration) and P36 (no `` `default_nettype `` directive), alongside NAM-09 (library cells and macros are instantiated only in wrappers and named `u_dont_touch_<function>`), NAM-10 (group prefixes `ctrl`, `sts`, `pad`, `dma`, `power`, `debug`, `rst_n` for integration-boundary ports), COM-13/P37 (one signal is assigned by one `if` / `else if` chain or one `case` / `casez` per process, never by several independent statements), SCP-03, FIL-04 to FIL-06, TYP-06, ENM-06, COM-06, and PAR-04.

**VI:** Rule coding mặc định ([spec_template/VLSIT_RTL_Design_Rule.md](spec_template/VLSIT_RTL_Design_Rule.md)) quy định đặt tên, cấu trúc file và danh sách cấm P1 đến P37. Rule gồm TYP-07/P31 (thứ tự chiều MSB tới LSB), COM-09/COM-10/P32 (toán tử bitwise trong biểu thức giá trị và toán tử logical chỉ trong điều kiện), COM-11/P33 (tối đa bốn tầng điều khiển lồng nhau), COM-06/P34 (function chỉ đọc đối số của nó, không dùng task trong RTL thiết kế), COM-12/P35 (mọi index biến luôn nằm trong dải ở mọi cấu hình) và P36 (không dùng `` `default_nettype ``), cùng NAM-09, NAM-10 (tiền tố nhóm `ctrl`, `sts`, `pad`, `dma`, `power`, `debug`, `rst_n` cho port ở biên tích hợp), COM-13/P37 (mỗi tín hiệu chỉ được gán trong một chuỗi `if` / `else if` hoặc một `case` / `casez` của mỗi process, không gán trong nhiều phát biểu độc lập), SCP-03, FIL-04 đến FIL-06, TYP-06, ENM-06, COM-06 và PAR-04.

**EN:** The block diagram of every specification is drawn with draw.io from the VLSIT symbol library: `vlsit_spec_diagram.py` of the skill `vlsit-asic-ip-microspec` builds the `.drawio` file from a JSON diagram spec, validates the library use, runs the geometry check, renders an SVG for the Markdown specification and inserts it into section 5.2 (rules R-018 to R-020 and R-027 to R-029 of that skill). The diagram spec and the `.drawio` source sit in the `figures/` folder of each design.

**VI:** Sơ đồ khối của mọi specification được vẽ bằng draw.io với thư viện symbol VLSIT: `vlsit_spec_diagram.py` của skill `vlsit-asic-ip-microspec` dựng file `.drawio` từ JSON mô tả sơ đồ, kiểm tra việc dùng thư viện, chạy kiểm tra hình học, xuất SVG cho specification Markdown và chèn vào mục 5.2 (rule R-018 đến R-020 và R-027 đến R-029 của skill). JSON mô tả và file nguồn `.drawio` nằm trong thư mục `figures/` của từng thiết kế.

**EN:** The skills `vlsit-asic-ip-microspec` (specification, waveforms) and `vlsit-rtl-generator` (RTL under this rule file, rule checker, lint, optional testbench) of the companion repository `VLSIT_CODEX_CLAUDE_SKILLS` were used for several designs of `common_rtl`. For a testbench the generator skill requires protocol assertions, saved simulated waveforms next to the specified ones, and, for a clock-domain crossing, runs in both the `VLSIT_SYNTHESIS` branch and the metastability-model branch.

**VI:** Skill `vlsit-asic-ip-microspec` (specification, waveform) và `vlsit-rtl-generator` (RTL theo file rule này, kiểm rule, lint, testbench tùy chọn) của repository đi kèm `VLSIT_CODEX_CLAUDE_SKILLS` đã được dùng cho nhiều thiết kế trong `common_rtl`. Với testbench, skill sinh RTL yêu cầu assertion cho giao thức, lưu waveform mô phỏng cạnh waveform trong specification và, với crossing giữa các miền clock, chạy cả nhánh `VLSIT_SYNTHESIS` lẫn nhánh có mô hình metastability.

**EN:** The register blocks (APB slave with control and status registers) are never written by hand: the git submodule `APB-CSR-Generator` (`https://github.com/nguyenquanicd/APB-CSR-Generator`, script `CSR_Generation.py`, embedded version 2.7: field types `rw`, `ro`, `rwi`, `w1c`, `w0c`, `w2c`, `r2c`, `wo`, repeated registers, one module for both clock architectures; `wo` stores software writes, exposes the value to hardware, reads as zero, and has an active-high hardware-clear input that synchronously clears storage with priority over software writes; its complete documentation is `APB-CSR-Generator/spec/CSR_Generator_Specification.md`) builds them from the CSR workbook `spec_template/VLSIT_CSR_Specification_Template.xlsx`. The skill `vlsit-asic-ip-microspec` plans the registers for it and `vlsit-rtl-generator` runs it (`vlsit_csr_generate.py`, rules R-039 to R-042). Clone with `git clone --recurse-submodules`, or run `git submodule update --init` after a clone.

**VI:** Khối thanh ghi (APB slave có thanh ghi điều khiển và trạng thái) không viết tay: submodule `APB-CSR-Generator` (`https://github.com/nguyenquanicd/APB-CSR-Generator`, script `CSR_Generation.py`, phiên bản nhúng 2.7: các kiểu field `rw`, `ro`, `rwi`, `w1c`, `w0c`, `w2c`, `r2c`, `wo`, thanh ghi lặp, một module cho cả hai kiến trúc clock; `wo` lưu dữ liệu software ghi, đưa giá trị ra hardware, đọc về 0 và có input hardware-clear active-high đồng bộ để xóa storage với ưu tiên cao hơn software write; tài liệu đầy đủ là `APB-CSR-Generator/spec/CSR_Generator_Specification.md`) sinh chúng từ workbook CSR `spec_template/VLSIT_CSR_Specification_Template.xlsx`. Skill `vlsit-asic-ip-microspec` lập kế hoạch thanh ghi cho generator và `vlsit-rtl-generator` chạy nó (`vlsit_csr_generate.py`, rule R-039 đến R-042). Clone bằng `git clone --recurse-submodules`, hoặc chạy `git submodule update --init` sau khi clone.

## Tools and environment | Công cụ và môi trường

**EN:** Use the tools required by the selected phase and available on the EDA host. A missing tool means that check was not run; generated files alone are not verification evidence.

**VI:** Dùng công cụ cần cho phase đã chọn và có trên máy EDA. Thiếu công cụ nghĩa là kiểm tra tương ứng chưa chạy; file được sinh không tự chứng minh verification pass.

| Tool/environment / Công cụ/môi trường | EN purpose | Mục đích |
|---|---|---|
| Claude Code or Codex CLI | Reads and performs command prompts or project skills. | Đọc và thực hiện command prompt hoặc project skill. |
| Linux, Bash, Environment Modules | Runtime assumed by the current scripts. | Môi trường mà các script hiện tại giả định. |
| Verilator | RTL lint. | Lint RTL. |
| Yosys; slang plugin when required by the SystemVerilog frontend | Synthesis and support for mutation workflow. | Synthesis và hỗ trợ mutation workflow. |
| Technology Liberty libraries, if mapped synthesis is requested | Provide cells and corners for the selected technology; GF180MCU is an example. | Cung cấp cell và corner cho công nghệ được chọn; GF180MCU là ví dụ. |
| Simulator with required SystemVerilog/SVA support | Compile and run the selected DUT tests and assertions; available features depend on the installed tool. | Compile và chạy testcase cùng assertion đã chọn; tính năng phụ thuộc công cụ được cài. |
| Pandoc | Converts the final Markdown+TeX specification to DOCX and provides PDF export. | Chuyển đặc tả Markdown+TeX cuối sang DOCX và hỗ trợ xuất PDF. |
| Typst or another Pandoc PDF engine | Required only when PDF output is selected; Typst is the default engine. | Chỉ cần khi chọn PDF; Typst là engine mặc định. |

**EN:** Artifacts record Verilator 5.041, Yosys 0.58/0.58+35, VCS, and Icarus 13.0. These are observed environment versions, not a tested compatibility matrix. sourceme.sh also loads a toolchain and lists tools from OSS CAD Suite; adapt it for the target IP. SymbiYosys or cocotb in the setup does not mean the repository contains a complete cocotb flow. Formal verification runs through `/formal_verification` with the formal tool the user supplies and a matching tool profile of the companion skill `vlsit-formal-verification`; a tool listed in `sourceme.sh` is not assumed to be installed or licensed.

**VI:** Artifact ghi nhận Verilator 5.041, Yosys 0.58/0.58+35, VCS và Icarus 13.0. Đây là phiên bản đã xuất hiện trong môi trường chạy, không phải compatibility matrix đã kiểm thử. sourceme.sh còn nạp toolchain và liệt kê công cụ từ OSS CAD Suite; cần điều chỉnh theo IP đích. Việc setup có SymbiYosys hoặc cocotb không đồng nghĩa repository có flow cocotb hoàn chỉnh. Formal verification chạy qua `/formal_verification` với công cụ formal do người dùng cung cấp và tool profile tương ứng của skill đi kèm `vlsit-formal-verification`; công cụ liệt kê trong `sourceme.sh` không được giả định là đã cài hoặc có license.

## Usage | Cách sử dụng

### 1. Prepare the environment | Chuẩn bị môi trường

~~~bash
git clone https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Flow.git VLSIT_RTL_Generator_AI_Model
cd VLSIT_RTL_Generator_AI_Model
~~~

**EN:** Review and adapt sourceme.sh before sourcing it. The script assumes /etc/profile.d/modules.sh, configured EDA/toolchain modules, and a PDK under /tools/PDK. It does not install tools and does not load VCS in the current version.

**VI:** Kiểm tra và điều chỉnh sourceme.sh trước khi source. Script giả định có /etc/profile.d/modules.sh, các module EDA/toolchain và PDK dưới /tools/PDK. Script không cài công cụ và phiên bản hiện tại không nạp VCS.

~~~bash
source sourceme.sh
~~~

**EN:** On Windows, use a Linux environment such as WSL or an EDA server, then adapt paths and tool setup. The shell scripts are not designed for direct PowerShell execution.

**VI:** Trên Windows, dùng môi trường Linux như WSL hoặc máy chủ EDA, sau đó điều chỉnh đường dẫn và cách nạp công cụ. Shell script không được thiết kế để chạy trực tiếp bằng PowerShell.

### 2. Prepare a project and specification | Chuẩn bị project và spec

1. **EN:** Work on a separate branch or copy to preserve reference snapshots.  
   **VI:** Làm việc trên branch hoặc bản sao riêng để giữ nguyên snapshot tham khảo.
2. **EN:** Put the design specification at `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md` (the TOP file) and one module specification per module written for the IP at `spec/modules/M<NN>_<module>.md`, linked from section 14.2; each module file has a block diagram whose function blocks (dashed outline) show the logic inside the module. Use an uppercase design-function name and replace spaces or hyphens with underscores (for example, `spec/VLSIT_FIFO_HDS.md`). Define interfaces, parameters, reset, functionality, timing, and error behavior.
   **VI:** Đặt đặc tả tại `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md` (file TOP) và mỗi module viết cho IP một file đặc tả tại `spec/modules/M<NN>_<module>.md`, link từ mục 14.2; mỗi file module có block diagram với các block function (khung nét đứt) thể hiện logic bên trong module. Tên chức năng viết hoa; thay khoảng trắng hoặc dấu gạch nối bằng dấu gạch dưới (ví dụ `spec/VLSIT_FIFO_HDS.md`). Mô tả interface, parameter, reset, chức năng, timing và error behavior.
3. **EN:** Provide IP-specific mappings, constraints, module hierarchy, and protocol-standard revisions in the specification and phase inputs. If the reusable command or schema itself needs maintenance, use the Claude `rtl-flow-maintainer` skill.<br>
   **VI:** Cung cấp mapping, constraint, hierarchy module và phiên bản chuẩn giao thức của IP trong đặc tả và input của từng phase. Nếu cần bảo trì command hoặc schema dùng chung, dùng skill Claude `rtl-flow-maintainer`.
4. **EN:** Shared JSON Schemas are in `.claude/skills/rtl-flow-maintainer/schemas/`. Design-run outputs remain in the design's own `schemas/` directory.<br>
   **VI:** JSON Schema dùng chung nằm trong `.claude/skills/rtl-flow-maintainer/schemas/`. Output của mỗi lần chạy vẫn nằm trong thư mục `schemas/` của thiết kế.

**EN:** Some snapshots contain input artifacts with names that overlap Claude command prompts. Check each file's role and source before using it as a baseline.

**VI:** Một số snapshot có artifact đầu vào trùng tên với prompt Claude command. Xác định vai trò và nguồn gốc của file trước khi dùng làm baseline.

### 3. Run in Claude Code | Chạy trong Claude Code

**EN:** Open Claude Code at the project root and enter slash commands in the conversation, not in a shell terminal.

**VI:** Mở Claude Code tại project root và nhập slash command trong hội thoại, không nhập trong terminal shell.

~~~text
/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md
~~~

**EN:** To draft a specification from an initial description:

**VI:** Để soạn spec từ mô tả ban đầu:

~~~text
/autoflow --describe
~~~

**EN:** Or run phases individually for detailed review:

**VI:** Hoặc chạy từng phase để review chi tiết:

~~~text
/spec_parser spec/VLSIT_<DESIGN_FUNCTION>_HDS.md
/config_ui
/verification_contract
/rtl_generator
/sva_generator
/tb_generator
/verification
/code_coverage
/spec_pdf_generator
~~~

**EN:** For existing RTL, replace `/rtl_generator` in that sequence with `/rtl_style_converter <source-rtl-directory>` and provide the top and a separate output directory. To use full autoflow with existing RTL, enter `/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md --rtl-source <source-rtl-directory>`. The converter can also run alone without a specification. Run one command at a time and satisfy its gate before the next dependent phase. The verification branch remains independent of RTL until DUT integration. `/code_coverage` is optional after baseline simulation and before Gate 5; return to `/verification` to complete Gate 5 when running it separately. See the [step-by-step guide](guideline.md) for inputs and outputs.

**VI:** Với RTL có sẵn, thay `/rtl_generator` trong thứ tự trên bằng `/rtl_style_converter <source-rtl-directory>` và cung cấp top cùng thư mục output riêng. Để dùng toàn flow với RTL có sẵn, nhập `/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md --rtl-source <source-rtl-directory>`. Bộ chuyển style cũng có thể chạy độc lập, không cần đặc tả. Chạy từng command và hoàn thành gate trước phase phụ thuộc. Nhánh verification vẫn độc lập với RTL đến khi tích hợp DUT. `/code_coverage` là tùy chọn sau baseline simulation và trước Gate 5; quay lại `/verification` để hoàn thành Gate 5 nếu chạy coverage riêng. Xem [hướng dẫn từng bước](guideline.md) về input và output.

**EN:** Review requirements before Gate 1, the verification contract before Gate 3a, property meaning/vacuity before Gate 3b, the test plan before Gate 4, and execution logs/gaps before Gate 5. Generation commands may create or update files in the working project.

**VI:** Review requirement trước Gate 1, verification contract trước Gate 3a, ý nghĩa/vacuity của property trước Gate 3b, test plan trước Gate 4, và log thực thi/gap trước Gate 5. Lệnh generation có thể tạo hoặc cập nhật file trong project làm việc.

### Final specification source and exports | Nguồn đặc tả cuối và file xuất

**EN:** `docs/specification.md` is the editable source of the final document. Use `$...$` for inline TeX math, `$$...$$` for display equations, and relative Markdown links for figures. After Gate 5, `/spec_pdf_generator` always creates Markdown and asks which additional formats are needed when not already specified. DOCX uses Pandoc; PDF uses Pandoc with Typst by default. Pandoc and a PDF engine are required only for their selected exports. Existing output files are not replaced unless the user authorizes `--force`.

**VI:** `docs/specification.md` là nguồn có thể chỉnh sửa của tài liệu cuối. Dùng `$...$` cho công thức TeX trong dòng, `$$...$$` cho công thức riêng dòng và link Markdown tương đối cho hình. Sau Gate 5, `/spec_pdf_generator` luôn tạo Markdown và hỏi định dạng bổ sung nếu user chưa chỉ định. DOCX dùng Pandoc; PDF dùng Pandoc với Typst mặc định. Chỉ cần cài Pandoc và PDF engine nếu chọn xuất định dạng tương ứng. File có sẵn không bị ghi đè nếu user chưa cho phép dùng `--force`.

### 4. Run in Codex CLI | Chạy trong Codex CLI

**EN:** Open Codex CLI at the project root and call the matching skill in the conversation. For example:

**VI:** Mở Codex CLI tại project root và gọi skill tương ứng trong hội thoại. Ví dụ:

~~~text
$source-command-autoflow
Use spec/VLSIT_<DESIGN_FUNCTION>_HDS.md
~~~

**EN:** Call an individual phase with its mapped skill. References such as /autoflow or /phase_name inside a skill refer to the source Claude prompt; they are not terminal commands.

**VI:** Gọi phase riêng bằng skill đã ánh xạ. Tham chiếu như /autoflow hoặc /phase_name bên trong skill là prompt Claude nguồn, không phải lệnh terminal.

### 5. Resume an interrupted flow | Tiếp tục flow bị gián đoạn

~~~text
/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md --from phase3b
/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md --from phase5
/autoflow spec/VLSIT_<DESIGN_FUNCTION>_HDS.md --from phase6
~~~

**EN:** Resume uses saved artifacts. Before continuing, confirm that the specification, configuration, RTL, and reports use the same baseline. Editing an input artifact can invalidate downstream results.

**VI:** Resume sử dụng artifact đã lưu. Trước khi tiếp tục, xác nhận spec, cấu hình, RTL và report thuộc cùng một baseline. Sửa artifact đầu vào có thể làm mất hiệu lực kết quả phía sau.

## Current limitations | Hạn chế hiện tại

- **Historical examples — EN:** The `example/` runs come from a much older version of the flow (August–September 2026, before the verification contract of 2026-10-10). Do not use them to evaluate the current flow; they may use older commands, gates, schemas or synthesis settings, so inspect source and logs before any reuse.<br>
  **VI:** Các run trong `example/` đến từ phiên bản flow rất cũ (tháng 8–9/2026, trước verification contract ngày 2026-10-10). Không dùng chúng để đánh giá flow hiện tại; chúng có thể dùng command, gate, schema hoặc cấu hình synthesis cũ, nên kiểm tra source và log trước khi tái sử dụng.
- **Schema drift — EN:** Some JSON artifacts omit fields or use formats that differ from the sample schemas; there is no unified automated validation.  
  **VI:** Một số JSON artifact thiếu trường hoặc khác định dạng schema mẫu; chưa có validation tự động thống nhất.
- **Evidence completeness — EN:** Some final logs, mutation wrappers, and working artifacts are not packaged, so snapshots alone may not reproduce every result.  
  **VI:** Một số log cuối, mutation wrapper và artifact làm việc không được đóng gói; chỉ từ snapshot có thể không tái lập được mọi kết quả.
- **Verification scope — EN:** Pass counts, property counts, and gate approval do not prove full requirement coverage. Some test cases report information or check default configuration only.  
  **VI:** Số lượng pass, property hay gate đã duyệt không chứng minh bao phủ đủ requirement. Một số test case chỉ cung cấp thông tin hoặc kiểm tra cấu hình mặc định.
- **Physical implementation — EN:** Synthesis and cell mapping do not establish timing closure. The repository has no complete STA, place-and-route, CDC/RDC, or sign-off flow.  
  **VI:** Synthesis và cell mapping không xác nhận timing closure. Repository chưa có flow STA, place-and-route, CDC/RDC hoặc sign-off hoàn chỉnh.
- **Documentation — EN:** DOCX and PDF files are derived exports; resolve conflicts by checking `docs/specification.md` and cited artifacts. Rendering depends on Pandoc and, for PDF, the selected engine.  
  **VI:** DOCX và PDF là file xuất dẫn xuất; khi có mâu thuẫn, đối chiếu `docs/specification.md` và artifact được trích dẫn. Kết quả render phụ thuộc Pandoc và engine được chọn cho PDF.

## Further reading | Đọc thêm

- [Manual workflow / Flow từng bước](guideline.md)
- [Automatic workflow prompt / Prompt autoflow](.claude/commands/autoflow.md)
- [Default RTL coding rules / Quy tắc RTL mặc định](spec_template/VLSIT_RTL_Design_Rule.md)
- [Reusable RTL library / Thư viện RTL dùng lại](common_rtl/README.md)
- [Spec parser authoring rules / Quy tắc biên soạn spec parser](.claude/skills/rtl-flow-maintainer/references/spec-parser-authoring-rules.md)
- [Active Claude Code commands / Claude Code command đang dùng](.claude/commands/)
- [Claude Code maintenance skill / Skill bảo trì Claude Code](.claude/skills/rtl-flow-maintainer/SKILL.md)
- [Codex CLI project skills / Skill Codex CLI](.agents/skills/)
- [JSON Schemas / JSON Schema](.claude/skills/rtl-flow-maintainer/schemas/)
- [Historical examples from an old flow version, not for evaluation / Ví dụ lịch sử từ phiên bản flow cũ, không dùng đánh giá](example/)
- [Architecture diagrams / Sơ đồ kiến trúc](agent_structure/)

## License | Giấy phép

**EN:** The analyzed snapshot has no LICENSE file. Confirm use and distribution terms with the repository owner. External EDA tools and PDKs have separate licenses.

**VI:** Snapshot đã rà soát không có file LICENSE. Xác nhận điều kiện sử dụng và phân phối với chủ repository. Công cụ EDA và PDK bên ngoài áp dụng license riêng.

## Reference design examples | Ví dụ thiết kế tham khảo

**EN — About the `example/` folders:** the saved examples were produced in August–September 2026 with a **much older version of this flow**, before the independent verification contract (Gates 3a/3b) was introduced on 2026-10-10; none of them contains `schemas/verification_contract.json`. Do **not** use them to evaluate the current flow, its commands, its gates, its verification quality or its results. They are kept only as historical artifacts.

**VI — Về thư mục `example/`:** các ví dụ được lưu ở tháng 8–9/2026 bằng **một phiên bản flow rất cũ**, trước khi verification contract độc lập (Gate 3a/3b) được đưa vào ngày 2026-10-10; không ví dụ nào có `schemas/verification_contract.json`. **Không** dùng chúng để đánh giá flow hiện tại, command, gate, chất lượng verification hay kết quả của flow. Chúng chỉ được giữ làm artifact lịch sử.

**EN:** These snapshots show how an early version of the flow was applied to two design types. They explain the saved artifacts and their evidence limits only. Their metrics describe individual runs under that old version and say nothing about the current flow or about other designs.

**VI:** Các snapshot cho thấy một phiên bản đầu của flow đã được áp dụng cho hai loại thiết kế. Chúng chỉ giải thích artifact đã lưu và giới hạn bằng chứng. Số liệu phản ánh từng lần chạy dưới phiên bản cũ đó, không nói gì về flow hiện tại hay thiết kế khác.

| Snapshot | Saved artifacts / Artifact đã lưu | Evidence limits / Giới hạn bằng chứng |
|---|---|---|
| RISCV_23_08_2026 | EN: RV32IM processor core; 18 RTL files (17 modules and 1 package); 191 requirements; 181 property records; GF180 synthesis artifacts.<br/>VI: RV32IM processor core; 18 file RTL (17 module và 1 package); 191 requirement; 181 property record; artifact synthesis GF180. | EN: Stops at Gate 3; 0 requirements signed off. The RTM records 83 vacuous properties in the smoke test.<br/>VI: Dừng ở Gate 3; 0 requirement được sign-off. RTM ghi nhận 83 property vacuous trong smoke test. |
| RISCV_24_08_2026 | EN: RV32IM processor core; 35 assertion records; report states 24/24 test cases passed and 8/23 requirements signed off.<br/>VI: RV32IM processor core; 35 assertion record; report ghi 24/24 test case pass và 8/23 requirement sign-off. | EN: The packaged simulation log is an older failed run. The final passing log referenced by the report is absent from the snapshot.<br/>VI: Log simulation được đóng gói là lần chạy cũ bị fail. Log pass cuối mà report tham chiếu không có trong snapshot. |
| DOWNSCALER_03_09_2026 | EN: AXI4-Stream data-width downscaler; 4 RTL modules; default 64-bit to 32-bit; report states 11 test cases passed and 1 N/A, with 12/16 requirements signed off.<br/>VI: AXI4-Stream data-width downscaler; 4 module RTL; mặc định 64-bit xuống 32-bit; report ghi 11 test case pass, 1 N/A và 12/16 requirement sign-off. | EN: Timing has not been checked by STA. Width ratios outside the default configuration need their own regression.<br/>VI: Timing chưa được kiểm tra bằng STA. Tỷ lệ width ngoài cấu hình mặc định cần regression riêng. |

### RV32IM processor core | Lõi xử lý RV32IM

**EN:** The core snapshot shows an IF → ID → EX → MEM → WB pipeline with a register file, hazard/forwarding control, CSR, and trap control. EX contains the ALU, branch unit, and multiply/divide units; MEM uses an LSU. WB writes back to the register file and has no separate WB module. The I-bus and D-bus use a custom valid/ready protocol.

**VI:** Snapshot core thể hiện pipeline IF → ID → EX → MEM → WB cùng register file, hazard/forwarding control, CSR và trap control. EX gồm ALU, branch unit và multiply/divide; MEM dùng LSU. WB ghi dữ liệu về register file, không có module WB riêng. I-bus và D-bus dùng giao thức valid/ready tùy chỉnh.

**EN:** The two RISC-V folders are independent snapshots, not sequential revisions: the 23 Aug snapshot uses spec revision 0.4, while the 24 Aug snapshot uses revision 0.2. Update absolute paths in file lists and compile scripts before running elsewhere. Compiling a testbench alone is not complete verification with SVA and mutation.

**VI:** Hai thư mục RISC-V là snapshot độc lập, không phải các revision nối tiếp: snapshot 23 Aug dùng spec revision 0.4, snapshot 24 Aug dùng revision 0.2. Cập nhật đường dẫn tuyệt đối trong file list và compile script trước khi chạy ở máy khác. Chỉ compile testbench không phải verification đầy đủ có SVA và mutation.

### AXI4-Stream data-width downscaler | Bộ giảm độ rộng dữ liệu AXI4-Stream

**EN:** The downscaler snapshot uses the path S_AXIS → width_split → FIFO → m_axis_if → M_AXIS. It splits beats in LSB-first order, forwards TKEEP per slice, and forwards TLAST on the last slice. It converts AXI4-Stream data width; it does not downscale image resolution.

**VI:** Snapshot downscaler dùng luồng S_AXIS → width_split → FIFO → m_axis_if → M_AXIS. Thiết kế chia beat theo thứ tự LSB-first, truyền TKEEP theo từng slice và truyền TLAST ở slice cuối. Đây là bộ chuyển đổi độ rộng dữ liệu AXI4-Stream, không giảm độ phân giải ảnh.

**EN:** To run the default configuration with Icarus from the repository root:

**VI:** Để chạy cấu hình mặc định bằng Icarus từ repository root:

~~~bash
cd example/DOWNSCALER_03_09_2026
bash src/tb/run_icarus_sim.sh
~~~

**EN:** The script compiles and simulates into sim/, but does not run SVA. A timing test case marked N/A still increments the snapshot testbench's pass counter; inspect each test result instead of relying only on the PASS total.

**VI:** Script compile và simulate vào sim/, nhưng không chạy SVA. Test timing đánh dấu N/A vẫn làm tăng bộ đếm pass trong testbench snapshot; cần xem kết quả từng test thay vì chỉ dựa vào tổng PASS.

## Specification and testcase quality / Chất lượng đặc tả và testcase

**EN** — The HDS template requires section 11.2 subsections for initialization, interrupt, DMA and operating modes, with scope, prerequisites, limitations and a step table per applicable sequence. Gate 4 requires at least ten distinct integrated cases covering all primary functions. Each case has a software or transaction flow header and at least five executable specification-backed checks. Gate 5 requires actual check and fault evidence, per-case waveforms and engineer review. Both command sets use the same [gate evidence checker](scripts/README.md#gate-4-and-gate-5-evidence), including on resume and before final export. A false PASS or misrepresented evidence triggers INTEGRITY_HOLD. See the [HDS example](spec_template/examples/digital_signature_software_sequences.md) and [verification rules](spec_template/VLSIT_Verification_Rule.md).

**VI** — Mục 11.2 của đặc tả có các mục con cho khởi tạo, ngắt, DMA và chế độ sử dụng. Mỗi trình tự áp dụng ghi phạm vi, điều kiện, giới hạn và bảng bước. Gate 4 yêu cầu ít nhất 10 testcase tích hợp bao phủ mọi chức năng chính. Mỗi case có header mô tả luồng phần mềm hoặc giao dịch và ít nhất 5 điểm kiểm tra thực thi được theo đặc tả. Gate 5 yêu cầu bằng chứng thực thi, bắt lỗi, waveform riêng và kỹ sư review. Codex và Claude dùng chung bộ kiểm tra bằng chứng khi tiếp tục flow hoặc xuất tài liệu cuối. PASS giả hoặc báo cáo sai bằng chứng kích hoạt INTEGRITY_HOLD.
