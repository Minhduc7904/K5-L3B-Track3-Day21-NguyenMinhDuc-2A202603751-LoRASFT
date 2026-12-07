# LAB 21 · Báo cáo (1 trang)

Nhóm: Nguyễn Minh Đức (cá nhân) · Máy: Colab T4 · Adapter: live do tôi train
Đường: LogiX · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-NguyenMinhDuc-2A202603751-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: [Drive](https://drive.google.com/drive/folders/1JVoj6dmfHjXJA4HeEOcdldze-45LSnmo?usp=sharing) (adapter: `adapters/n21-lora`; GGUF f16, Q8_0, Q4_K_M: `gguf/`) · Công cụ AI đã dùng: Claude Code (viết notebook Colab và script phụ, soạn nháp nhận xét và báo cáo, gỡ lỗi)

## 1 · Mask audit
Chỉ 37 / 1194 token (3.1%) mang loss: quyết định cuối `<tool_call>…</tool_call>` và `<|im_end|>`.
System prompt, câu người dùng, các lượt trước và tool result chỉ là context. Tool result bị loại vì đó là dữ liệu
hệ thống trả về; train lên nó là dạy model tự bịa kết quả. Chi tiết: `mask_audit.md`.

## 2 · Train
Config: r = 16, α = 32, target all-linear, lr 2e-4, 1 epoch, seed 21, contract tool, fp16 · rows: 1040
(3.08% token mang loss) · 130 step · 10,092,544 tham số train được · thời gian: 12.1 phút.
Dữ liệu: 1058 trajectory → 782 sau lọc verdict → 727 sau khử trùng → 1040 dòng (mỗi quyết định một dòng),
tách theo `task_id` nên task dev không vào train.
Loss giảm từ 0.65 (step 5) xuống 0.004 (step 130), nhưng loss không chứng minh model làm đúng task: chỉ §3 trả lời được.

## 3 · Base vs adapted trên cùng 60 dev task IDs (k = 3)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.25 | 14121 |
| adapted | zero | 0.97 | 3425 |
| regression: contract SQL | base → adapted (cùng prompt few) | 0.13 → 0.30 | 2216 → 1462 |

Base zero chỉ đạt pass^k 0.08, nên baseline là `few`. Prompt many-shot không chạy được (CUDA out of memory trên T4).

Kết luận: trên contract tool, adapter thắng rõ prompt tốt nhất đã thử của base (0.25 → 0.97) và tốn ít token hơn khoảng
4 lần cho mỗi lượt giải được. Đổi lại là 12.1 phút train và phải quản lý thêm một adapter. Base thường hỏng vì không
gọi `get_shipment` trước khi trả lời, hoặc không thực hiện hành động (đổi xe, tạo ticket); adapted chỉ còn 3 lượt hỏng.
Trên SQL, nơi không train, không thấy suy giảm: pass^k tăng 0.17 và tỉ lệ đúng format tăng 0.69 → 0.98. Tuy vậy SQL
vẫn yếu (0.30), và tôi chưa kiểm chứng vì sao train tool-call lại giúp format SQL.

## 4 · Export (30 dev task đầu, k = 3)

> Bổ sung sau hạn 23:59 ngày 07/12: bước export chạy xong khoảng 00:28 ngày 08/12.

| file | MB | pass^k |
|---|---|---|
| trước export (HF, cùng 30 task) | — | 0.97 |
| n21-f16.gguf | 1198.2 | 0.97 |
| n21-Q8_0.gguf | 639.4 | 0.97 |
| n21-Q4_K_M.gguf | 396.7 | 0.93 |

GGUF có mang chat template và được chạy bằng `llama-server --jinja` (có gửi `enable_thinking=false`).
f16 và Q8_0 giữ nguyên pass^k; Q8_0 nhỏ bằng khoảng một nửa f16 nên là lựa chọn tôi sẽ dùng. Q4_K_M mất 1 trong 30 task:
ở `A-0084`, bản trước export đúng 3/3 lượt còn Q4_K_M chỉ đúng 1/3, và Q4_K_M có 3 lượt chọn sai loại xe (truck thay vì van).
pass^1: 0.98 trước export, 0.99 (f16, Q8_0), 0.96 (Q4_K_M); chênh lệch cỡ một vài lượt như vậy có thể chỉ do lấy mẫu.

## 5 · Điều chúng tôi chưa chắc
Chỉ có 60 task dev, k = 3, một seed train và một máy. Dữ liệu synthetic (LogiX-VN hư cấu); task dev và train có thể
cùng khuôn câu hỏi, nên 0.97 chưa nói được model sẽ làm thế nào với yêu cầu thật. Chưa thử many-shot, nên không biết
base có thể mạnh hơn 0.25 bao nhiêu.
Phần export chỉ đo 30 / 60 task, nên một task đã là 0.03 điểm pass^k. Mỗi file mất 34–41 phút để chấm; tôi chưa kiểm tra
`llama-server` có thực sự dùng GPU hay không.
