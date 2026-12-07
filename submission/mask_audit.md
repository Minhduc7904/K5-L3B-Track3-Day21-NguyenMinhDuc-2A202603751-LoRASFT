# Mask audit · A-0002 · decision 3/4

Người dùng: Lo lx-0260 bi tre, doi sang xe khac phu hop giup toi.

## Phần được tính loss (37 / 1194 token)

```text
<tool_call>
{"name": "assign_vehicle", "arguments": {"shipment_id": "LX-0260", "vehicle_id": "XL-89"}}
</tool_call><|im_end|>
```

## Phần bị loại khỏi loss (trích)

```text
"customer_id": "C-002", "origin_hub": "CT1", "dest_city": "Cần Thơ", "status": "in_transit", "cold_chain": 0, "weight_kg": 1800, "promised_date": "2027-03-13", "vehicle_id": "XL-90"}
</tool_response><|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "find_vehicles", "arguments": {"hub": "CT1", "vehicle_type": "truck", "min_capacity_kg": 1800}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
[{"vehicle_id": "XL-89", "type": "truck", "capacity_kg": 3000}, {"vehicle_id": "XL-87", "type": "truck", "capacity_kg": 5000}]
</tool_response><|im_end|>
<|im_start|>assistant
<think>

</think>


```

| Kiểm tra | Kết quả |
|---|---|
| Tool result có bị tính loss không | False |
| Prompt lúc inference là prefix của text training | True |
| Số token supervised theo mode | {'decision': 37, 'all-assistant': 106, 'everything': 1194} |
| Render cả trajectory: số lượt có prefix đúng | 1/4 |

## Nhận xét của bạn

1. Chỉ có 37 / 1194 token (3.1%) mang loss: đúng quyết định cuối `assign_vehicle` và token `<|im_end|>`, nên model học cả cách gọi tool lẫn cách dừng; system prompt, câu của người dùng, các lượt trước và tool result chỉ là context.
2. Tool result không mang loss vì đó là dữ liệu do hệ thống trả về, không phải thứ model được phép viết ra; train lên nó là dạy model tự bịa kết quả (ví dụ tự nghĩ ra xe `XL-89`) thay vì gọi tool rồi chờ.
3. Ở mode `everything`, cả 1194 token đều mang loss, gồm system prompt và tool result: phần quyết định cần học chỉ còn khoảng 3% tín hiệu, phần lớn loss dành cho việc chép lại văn bản mà model không bao giờ phải sinh.
4. Mode `all-assistant` (106 token) nghe hợp lý, nhưng khi render cả trajectory thì chỉ 1/4 lượt có prefix trùng với prompt lúc inference, do các lượt trước không có khối `<think></think>` rỗng; vì vậy lab tách mỗi quyết định thành một dòng riêng.
