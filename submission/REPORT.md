# LAB 21 · Báo cáo (1 trang)

Nhóm: Nguyễn Minh Đức (cá nhân) · Máy: Colab T4 · Adapter: live do tôi train
Đường: LogiX · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-NguyenMinhDuc-2A202603751-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: chưa có tại thời điểm commit này · Công cụ AI đã dùng: Claude Code (viết notebook Colab và script phụ, soạn nháp nhận xét và báo cáo, gỡ lỗi)

> **Bản nộp tạm:** các bước 3 và 4 đang chạy trên Colab, số liệu chưa được đưa vào repo.

## 1 · Mask audit
Chỉ 37 / 1194 token (3.1%) mang loss: quyết định cuối `<tool_call>…</tool_call>` và `<|im_end|>`.
System prompt, câu người dùng, các lượt trước và tool result chỉ là context. Tool result bị loại vì đó là dữ liệu
hệ thống trả về; train lên nó là dạy model tự bịa kết quả. Chi tiết: `mask_audit.md`.

## 2 · Train
Config: r = 16, α = 32, target all-linear, lr 2e-4, 1 epoch, contract tool. Dữ liệu lọc theo verdict, khử trùng,
mỗi quyết định một dòng, tách theo `task_id` (task dev không vào train).
Loss không được dùng để kết luận: loss giảm không chứng minh model làm đúng task, chỉ pass trên dev mới trả lời được.

## 3 · Base vs adapted trên cùng dev task IDs
Chưa có số trong repo tại thời điểm commit này.
Prompt many-shot không chạy được: hết bộ nhớ GPU (CUDA out of memory) trên T4, nên baseline chỉ chọn giữa `zero` và `few`.

## 4 · Export
Chưa có số trong repo tại thời điểm commit này.

## 5 · Điều chúng tôi chưa chắc
Phép đo dự kiến chỉ gồm 60 task dev, k = 3, một seed train và một máy. Dữ liệu là synthetic (LogiX-VN hư cấu)
nên kết quả không nói được model sẽ làm thế nào với yêu cầu thật.
