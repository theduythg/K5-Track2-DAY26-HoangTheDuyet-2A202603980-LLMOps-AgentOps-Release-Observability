# Báo cáo Day 26 · Hoàng Thế Duyệt

## 1. Thông tin

- MSSV `2A202603980`. Thông tin liên hệ theo hồ sơ LMS.
- Môi trường Windows PowerShell, Python 3.13.18. Bộ thường `ds-c053989d6e`, bộ cao điểm `ds-5f1704d7ad`, mỗi lần eval đầy đủ có 20 ticket.
- [Repository cá nhân](https://github.com/theduythg/K5-Track2-DAY26-HoangTheDuyet-2A202603980-LLMOps-AgentOps-Release-Observability)

MSSV làm seed cho việc lấy mẫu ticket và tham gia chọn loại hotfix. Chạy lại 13 lượt eval cho cùng output và metric trên từng ticket. Bốn kết quả gate cũng khớp. Bộ report do CLI sinh lưu 250 trace ID khác nhau. Hotfix khớp kết quả `make-fault` với MSSV và bundle v2.

## 2. CP1 · Trace agent ADK

`hello_agent` được hướng dẫn gọi `say_hello` trước khi trả lời. Example 2 đặt tên `hello-agent-request`, tag `google-adk` và `cookbook`, metadata `example=named-trace`. Example 3 lưu kết quả vào `research_notes`, rồi `writer` đọc biến đó trong instruction. Example 4 tạo trace ID trước khi mở span `adk-request` và dùng cùng ID để gửi score `user-feedback` kiểu `NUMERIC`, giá trị `1`, comment `The answer was helpful.`.

CP1 chạy đủ bốn ví dụ bằng Gemini và Langfuse Cloud. API Langfuse xác nhận cây span, tag, metadata, token và score. Các liên kết dưới đây cần quyền xem project. [Log chạy CP1](../../submission/evidence/cp1-cloud-run.txt) · [Đối chiếu Langfuse Cloud](../../submission/evidence/langfuse-cloud-verification.txt)

| Ví dụ | Trace ID | Bằng chứng trên Langfuse |
|---|---|---|
| 1 | `1f9ed212abef027b7694ab1688bbf2a9` | Span tool `say_hello` và hai lượt LLM. [Ảnh trace](../../submission/evidence/cp1-trace-example1.jpg) · [Trace 1](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/1f9ed212abef027b7694ab1688bbf2a9) |
| 2 | `ff47a48300efa0e4f48f88c1e98bbf70` | Tag `google-adk`, `cookbook` và metadata `example=named-trace`. [Ảnh tag và metadata](../../submission/evidence/cp1-trace-named.jpg) · [Trace hello-agent-request](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/ff47a48300efa0e4f48f88c1e98bbf70) |
| 3 | `2554a4db196eb512275a0e653bd0d850` | `researcher` và `writer` có span riêng cùng hai lượt LLM ghi nhận 410 và 733 token. [Ảnh cây span](../../submission/evidence/cp1-trace-pipeline.jpg) · [Trace research-pipeline](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/2554a4db196eb512275a0e653bd0d850) |
| 4 | `86f48087e0478d24f800e9ef89693597` | Score `user-feedback=1`, kiểu `NUMERIC`, comment `The answer was helpful.`. [Ảnh score](../../submission/evidence/cp1-trace-score.jpg) · [Trace adk-request](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/86f48087e0478d24f800e9ef89693597) |

`Runner.run()` chạy agent ở luồng nền, nên OTel context từ `propagate_attributes` của luồng gọi không sang được các span ADK. `Runner.run_async()` tạo các span trong async context đang giữ các thuộc tính đó. Trong lần chạy này, tên `hello-agent-request`, hai tag và metadata xuất hiện trên trace của Example 2. [Tích hợp Google ADK của Langfuse](https://langfuse.com/integrations/frameworks/google-adk)

## 3. CP2 · Release unit và baseline

Digest v1 là `sha256:417e8368e80dc27a`. `model`, `params`, `prompt` và `tools` được chuẩn hóa thành JSON với key sắp xếp ổn định ở mọi cấp rồi băm SHA-256. `name`, `description` và `commit_message` mô tả bundle nên được bỏ qua. Thứ tự phần tử trong danh sách vẫn được giữ. Kiểm tra trên bản sao riêng cho thấy sửa `temperature` từ `0.2` sang `0.3` làm digest thành `sha256:f749318531a3be89`; CLI thoát mã `1` khi đối chiếu với digest đã đăng ký. Điều này bảo vệ khả năng tái hiện bản cũ khi nhãn `production` di chuyển. [Registry](../../release/registry.json) · [Log thử digest](../../submission/evidence/cp2-digest-check.txt)

Baseline chấm đủ 20/20 ticket, score 80,00%, JSON hợp lệ 100%, lỗi tool 0%, p95 1.084,5 ms và chi phí 0,000064 USD/ticket. `category` đạt 90%, còn `priority` và `escalate` cùng thấp nhất ở 75%. Các item dưới đây lấy từ report `eval-main-ff71a2ba`, version `v1-417e8368`. [Ảnh lọc theo version](../../submission/evidence/cp2-langfuse-filter-v1.jpg) · [Report v1](../../submission/reports/eval-v1-417e8368.json) · [Nhãn gold](../../data/tickets.jsonl)

| Ticket | Field sai | v1 trả | Gold | Trace ID |
|---|---|---|---|---|
| `T005` | `priority` | `P3` | `P2` | [Ảnh trace](../../submission/evidence/cp2-trace-v1-t005.jpg) · [`03841eb83c4ff529e190cb0f5eb49aa0`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/03841eb83c4ff529e190cb0f5eb49aa0) |
| `T006` | `escalate` | `true` | `false` | [Ảnh trace](../../submission/evidence/cp2-trace-v1-t006.jpg) · [`30ed11c06f27bbcfd03e485acf6f62f3`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/30ed11c06f27bbcfd03e485acf6f62f3) |
| `T033` | `priority`, `escalate` | `P3`, `false` | `P1`, `true` | [Ảnh trace](../../submission/evidence/cp4-trace-v1-t033.jpg) · [`f4f6bbdb43c9160cbcef2a1f91613e65`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/f4f6bbdb43c9160cbcef2a1f91613e65) |

## 4. CP3 · Eval gate

- `eval --bundle release/bundles/v1.yaml --limit 10` tạo candidate 10 ticket. `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json` trả `INCONCLUSIVE`, exit `2`. Candidate được chấm đủ 10/10 nhưng policy cần 15 mẫu. [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt)
- `eval --bundle scratch/v1-temp.yaml` thử tăng `temperature` từ `0.2` lên `1.3` với 20 ticket. Gate so với cùng baseline trả `FAIL`, exit `1`. JSON hợp lệ 90% so với sàn 95%, score giảm từ 80% xuống 50% (giảm 30 điểm phần trăm, giới hạn 2). Ba check còn lại đạt. [Bundle thử](../../scratch/v1-temp.yaml) · [Report](../../submission/reports/eval-v1-temp.json) · [Log gate](../../submission/evidence/cp3-gate-scratch.txt)

`INCONCLUSIVE` chỉ ra cần bổ sung bằng chứng trước khi xét chất lượng. `FAIL` chỉ ra đã có đủ bằng chứng và có ít nhất một check vi phạm policy. `score_drop` đo mức suy giảm so với bản đang phục vụ. Với v1 đạt 80%, một candidate đạt 77% vẫn vượt sàn giả định 75% nhưng giảm 3 điểm phần trăm, vượt giới hạn 2 của `gate-v1`.

## 5. CP4 · Candidate và phát hành

v2 bổ sung quy tắc P1–P3 theo tác động, điều kiện chuyển cấp và ví dụ, dùng cùng `logix-mini`, tham số decoding và schema `lookup_order`. Digest là `sha256:f7d2e53e3c992d43`. [Bundle v2](../../release/bundles/v2.yaml)

| Metric | v1 | v2 |
|---|---:|---:|
| Score | 80,00% | 93,33% |
| Category | 90% | 95% |
| Priority | 75% | 95% |
| Escalate | 75% | 90% |
| JSON hợp lệ | 100% | 100% |
| Lỗi tool | 0% | 0% |
| p95 latency | 1.084,5 ms | 1.130,9 ms |
| Chi phí/ticket | 0,000064 USD | 0,000080 USD |

Prompt dài hơn làm chi phí tăng 25% (`1,2500×`, trần `2,0×`) và p95 tăng 46,4 ms (`1,0428×`, trần `1,3×`). Trên cùng `T033`, v2 sửa đồng thời `priority=P3` thành `P1` và `escalate=false` thành `true`, khớp gold. `T010` vẫn chuyển cấp sai nên v2 còn hạn chế ở trường này. [Baseline lần promote](../../submission/reports/rel-15b14c3a20-baseline.json) · [Candidate lần promote](../../submission/reports/rel-15b14c3a20-candidate.json) · [Ảnh v1 với T033](../../submission/evidence/cp4-trace-v1-t033.jpg) · [Ảnh v2 với T033](../../submission/evidence/cp4-trace-v2-t033.jpg) · [Trace v2 `0344604440e4e1707c60a87a0ed5b78e`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/0344604440e4e1707c60a87a0ed5b78e)

- `rel-abfe1e1c40` → `paused`. Với `--judge-timeout 0.3`, cả hai bên được chấm 15/20 (75%), dưới ngưỡng 90%. Production giữ v1. [Log pause](../../submission/evidence/cp4-release-paused.txt) · [Gate report](../../submission/reports/rel-abfe1e1c40-gate.json)
- `rel-15b14c3a20` → `promoted`. Lần chạy đầy đủ chấm 20/20, đạt cả năm check và dời nhãn production v1 → v2. [Log promote](../../submission/evidence/cp4-release-promoted.txt) · [Gate report](../../submission/reports/rel-15b14c3a20-gate.json)
- GitHub Actions chạy `eval-gate` trên PR #1 với baseline v1 và candidate v2. Check `gate` xanh, cả năm điều kiện đạt và PR đã được merge. [PR #1](https://github.com/theduythg/K5-Track2-DAY26-HoangTheDuyet-2A202603980-LLMOps-AgentOps-Release-Observability/pull/1) · [Lượt chạy Actions](https://github.com/theduythg/K5-Track2-DAY26-HoangTheDuyet-2A202603980-LLMOps-AgentOps-Release-Observability/actions/runs/48963214514/job/150596991189) · [Ảnh check xanh](../../submission/evidence/cp4-pr-green.jpg) · [Log CI cục bộ](../../submission/evidence/cp4-ci-local.txt)

## 6. CP5 · Báo cáo sự cố hotfix

| Giờ thực thi (GMT+7, 12/12/2026) | Sự kiện | Mã tham chiếu |
|---|---|---|
| 16:09 | CLI sinh v3 từ production v2 | `sha256:ae0ba3c930eca776` |
| 16:09:44 | Gate `FAIL`, release `blocked`, production giữ v2 | `rel-9e4d012c45` |
| 16:09:52 | Diễn tập override, nhãn production sang v3 | `rel-953f340edc`, `INC-2601` |
| 16:09:58 | Eval production v3, 20/20 JSON lỗi | `eval-main-d441f8a0` |
| 16:10:01 | Rollback production sang v2 | `rel-6d8e05c93b`, `INC-2601` |

Nguồn thời gian là audit UTC và report eval sau override, quy đổi sang GMT+7. GitHub Actions chạy PR #2 trên baseline v2, trả `FAIL` và exit `1`. PR hotfix giữ riêng. Bundle v3 đi kèm bộ hồ sơ để người chấm tái hiện sự cố. Registry cuối gắn nhãn production cho v2. [PR #2](https://github.com/theduythg/K5-Track2-DAY26-HoangTheDuyet-2A202603980-LLMOps-AgentOps-Release-Observability/pull/2) · [Lượt chạy Actions](https://github.com/theduythg/K5-Track2-DAY26-HoangTheDuyet-2A202603980-LLMOps-AgentOps-Release-Observability/actions/runs/48963448197/job/150597766904) · [Ảnh check đỏ](../../submission/evidence/cp5-pr-red.jpg) · [Log sinh hotfix](../../submission/evidence/cp5-make-fault.txt) · [Audit log](../../release/audit_log.jsonl) · [Log CI cục bộ](../../submission/evidence/cp5-ci-local.txt)

**Nguyên nhân gốc.** `diff` chỉ ra `params.max_tokens` giảm từ `256` xuống `40`. Cả 20 output sau override có `finish_reason=length`. Ở `T005`, output kết thúc giữa từ `tủ lạnh mi`, còn ở `T006` kết thúc giữa `trả hàng thành cô`. Cả hai bị cắt trong chuỗi `summary`, trước dấu đóng chuỗi và đóng object, trong khi output v2 ở cùng ticket parse được. Hai trace v3 mang version `v3-ae0ba3c9` và cảnh báo `JSON không hợp lệ (finish_reason=length)`. [Log diff](../../submission/evidence/cp5-diff.txt) · [Report production v3](../../submission/reports/eval-v3-hotfix-ae0ba3c9.json) · [Report v2 cùng bộ ticket](../../submission/reports/rel-9e4d012c45-baseline.json) · [Ảnh lỗi T005](../../submission/evidence/cp5-trace-hotfix-1.jpg) · [Ảnh lỗi T006](../../submission/evidence/cp5-trace-hotfix-2.jpg) · [Trace T005 `7fe762517737d3c04f12d13c9fda67f5`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/7fe762517737d3c04f12d13c9fda67f5) · [Trace T006 `babf25f7d4f37244a2390f5ea573e157`](https://cloud.langfuse.com/project/cmxk6u79l077dad0kkacx7ucx/traces/babf25f7d4f37244a2390f5ea573e157)

**Tác động.** JSON hợp lệ 100% → 0%, score 93,33% → 0%. Hai check hỏng là `json_valid_rate=0,00 < 0,95` và `score_drop=0,933333 > 0,02`. Với hai ngưỡng tuyệt đối hiện có, gate vẫn bắt được lỗi này nhờ sàn JSON 95%. Tỷ lệ lỗi tool vẫn là 0%, trong khi p95 giảm xuống 1.000,9 ms và chi phí giảm còn 0,000067 USD/ticket. Các cải thiện về tài nguyên đi kèm với việc output bị cắt. [Gate report](../../submission/reports/rel-9e4d012c45-gate.json)

**Override.** `emergency-promotion-v1`, ticket `INC-2601`, reason lưu trong audit là `Dien tap Day26: Sales yeu cau ap dung khan giam chi phi output`. Gate vẫn ghi `FAIL`. Quy trình thực tế nên yêu cầu người chịu trách nhiệm vận hành phê duyệt, lưu lý do và ticket, xác định thời hạn, theo dõi chỉ số theo digest và chuẩn bị version rollback. [Log override](../../submission/evidence/cp5-release-override.txt)

**Rollback.** `rollback --to-version 2 --reason "Khoi phuc JSON sau khi max_tokens=40 cat output" --ticket INC-2601` mất khoảng 3,412 giây trên máy này, tính cả khởi động CLI, đồng bộ nhãn Langfuse và thu kết quả lệnh. Registry đã có version v2 với bundle và digest đã xác minh. CLI đổi nhãn từ v3 về v2 và ghi audit, bỏ qua các bước build, deploy và eval lại cần có khi rollback bằng code. [Log rollback](../../submission/evidence/cp5-rollback.txt) · [Trạng thái cuối](../../submission/evidence/final-status.txt)

**Phòng ngừa.** Mọi thay đổi `max_tokens` cần có kết quả trên tập ticket dài và so sánh tỷ lệ `finish_reason=length` theo digest. Đặt `eval-gate` thành check bắt buộc trên `main`, rồi cảnh báo khi JSON hợp lệ giảm dưới 95% sau promote hoặc override.

## 7. Bonus

**B1 · Canary.** Test thứ nhất giữ session bucket 12 ở stable khi tăng traffic từ 5% lên 25% và 50%, trong khi session mới ở mức 25% vào canary. Hash ổn định giữ nguyên bucket, nhưng ngưỡng mới vẫn có thể chuyển bucket đó từ stable sang canary nếu đánh giá lại mỗi lượt. Test thứ hai xác minh `abort()` trả danh sách canary đang mở theo thứ tự, giữ phiên đó trên canary cho tới khi đóng và đưa phiên mới về stable ngay cả khi phần trăm bị tăng lại. [Test canary](../../tests/test_my_canary.py)

**B2 · Drift.** PSI `0,2686` ở mức `drift`. Phân phối lấy từ 20 ticket bộ thường và cả 40 ticket cao điểm. `giao_tre` tăng 35,0% → 57,5%, `hang_hong` giảm 15,0% → 5,0%. Eval lấy 20 ticket peak theo MSSV. Với cùng digest v2, score giảm 93,33% → 86,67%, category giảm 95% → 80%, JSON hợp lệ giảm 100% → 90%, priority giảm 95% → 90% và escalate giữ 90%. Hai tập có ticket khác nhau, nên kết quả chỉ cho thấy thay đổi đồng thời với drift trong lần chạy này. Đề xuất theo dõi khi PSI ≥ 0,10 và cảnh báo khi vượt 0,20 trong hai cửa sổ liên tiếp đã đủ mẫu, rồi đối chiếu JSON hợp lệ và score theo category. [Log PSI](../../submission/evidence/b2-drift.txt) · [Report peak](../../submission/reports/eval-v2-peak.json)

## 8. Khó khăn và cách xử lý

`py` chưa nhận diện Python cài sẵn. Dùng runtime Python 3.13.18 có trên máy để tạo `.venv` riêng và cài các thư viện trong `requirements.txt`. `pytest` chạy trong môi trường này đạt 11/11 test.

Lần kiểm tra đầu thiếu khóa Gemini và Langfuse. Sau khi cấu hình `.env` và cấp quyền kết nối mạng, CP1 chạy được và các report cuối của CP2–CP5, B2 đều có trace ID. Registry lưu ba phiên bản Langfuse tương ứng với v1, v2 và v3. Các link Cloud cần quyền xem project. Bộ hồ sơ kèm ảnh dashboard cho từng trace được trích dẫn và log xác minh qua API. [Log preflight ban đầu](../../submission/evidence/cp1-preflight.txt) · [Đối chiếu Langfuse Cloud](../../submission/evidence/langfuse-cloud-verification.txt)

GitHub tắt workflow khi fork repo. Sau khi bật Actions trên fork và mở lại PR #1, workflow chạy với đúng baseline v1. PR #2 chạy sau đó với baseline v2. Cả hai lần chạy đều có log gate và ảnh kết quả trong bộ hồ sơ. Link repo dùng để tự nộp trên LMS.

## 9. Tự đánh giá

Ước tính theo bằng chứng hiện có, còn phụ thuộc test ẩn và chấm tay. C1 `10/10`, C2 `15/15`, C3 `25/25`, C4 `20/20`, C5 `20/20`, C6 `9/10`, tổng `99/100`. Bonus B1 `5/5`, B2 `5/5`. Học viên tự nộp link repo trên LMS.

Phần học được nhiều nhất là cách đọc quyết định gate cùng trạng thái production. `paused` giữ v1 vì coverage chỉ 75%, `blocked` giữ v2 vì chất lượng thực sự hỏng, và rollback khôi phục v2 đã đăng ký chỉ bằng việc dời nhãn.

## 10. Tài liệu tham khảo

- Tài liệu lab [CHECKPOINTS.md](../../CHECKPOINTS.md), [RUBRIC.md](../../RUBRIC.md) và [policy gate-v1](../../release/policy.yaml).
- [Langfuse Cookbook tích hợp Google ADK](https://langfuse.com/integrations/frameworks/google-adk) và [tài liệu Workflow của Google ADK](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md).
- Codex (OpenAI) hỗ trợ cài TODO, thiết kế prompt v2, chạy và đối chiếu kết quả CLI cho MSSV này, viết test canary và soạn báo cáo để học viên duyệt.
