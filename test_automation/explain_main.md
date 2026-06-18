# Hướng dẫn chi tiết mã nguồn `main.py` (Hệ thống kiểm thử tự động ECU)

Tài liệu này giải thích chi tiết hoạt động của file [main.py](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/main.py) trong dự án **Auto ECU Test**. 

---

## 1. Tổng quan kiến trúc hệ thống

Hệ thống hoạt động theo mô hình **Hardware-in-the-Loop (HIL) giả lập**, kiểm thử hộp đen (Black-box Testing) bằng cách giao tiếp trực tiếp với tiến trình nhị phân của ECU viết bằng ngôn ngữ C.

```mermaid
graph LR
    subgraph Python (Test Engine)
        main[main.py] -- "1. Gửi gói tin lệnh (4 bytes)" --> stdin
        stdout -- "3. Nhận phản hồi (2 bytes)" --> main
        main -- "4. Xuất kết quả" --> report[Test_Report.html]
    end
    
    subgraph C (ECU Simulator)
        stdin[stdin / Input Pipe] --> ecu[ecu_brake_sim]
        ecu --> process[process_command]
        process --> stdout[stdout / Output Pipe]
    end
```

1. **Python Script (Test Engine):** Tạo gói tin nhị phân thô (4 bytes), đẩy qua cổng đầu vào tiêu chuẩn (`stdin`) của tiến trình ECU.
2. **C Program (ECU Simulator):** Đọc gói tin từ `stdin`, thực hiện kiểm tra kiểm lỗi (checksum, mã lệnh, giới hạn áp lực phanh), phản hồi kết quả trạng thái (2 bytes) qua cổng đầu ra tiêu chuẩn (`stdout`).
3. **Python Script (Test Engine):** Đọc kết quả từ `stdout`, giải mã, chấm điểm tự động và xuất báo cáo HTML.

---

## 2. Giải thích chi tiết mã nguồn `main.py`

Dưới đây là phân tích chi tiết từng khối mã nguồn trong file [main.py](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/main.py).

### 2.1. Thư viện sử dụng
```python
import subprocess
import struct
import os
from test_automation import create_packet, get_test_suite, generate_html_report
```
*   `subprocess`: Dùng để khởi chạy và quản lý tiến trình con (chương trình mô phỏng ECU viết bằng C).
*   `struct`: Chuyển đổi giữa các kiểu dữ liệu của Python và các cấu trúc nhị phân C (dạng bytes).
*   `os`: Thực hiện các thao tác xử lý đường dẫn tệp tin để đảm bảo chương trình chạy ổn định trên các thư mục khác nhau.
*   `test_automation`: Module hỗ trợ chứa các hàm tạo gói tin, định nghĩa danh sách test cases và xuất báo cáo HTML.

---

### 2.2. Khởi chạy tiến trình ECU (C Simulator)
```python
current_dir = os.path.dirname(os.path.abspath(__file__))
ecu_path = os.path.join(current_dir, "../ecu_firmware/ecu_brake_sim")

if not os.path.exists(ecu_path):
    ecu_path = "./ecu_brake_sim"

try:
    ecu = subprocess.Popen(
        [ecu_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE
    )
except FileNotFoundError:
    print(f"[ERROR] Không tìm thấy file thực thi ECU tại: {ecu_path}")
    print("Vui lòng chạy lệnh biên dịch bên C trước: gcc main.c ecu_brake.c -o ecu_brake_sim")
    return
```
*   **Xác định đường dẫn:** Tìm kiếm file thực thi `ecu_brake_sim` dựa trên vị trí của file `main.py`.
*   `subprocess.Popen`: Khởi chạy file thực thi ECU dưới dạng một tiến trình con.
    *   `stdin=subprocess.PIPE`: Mở đường ống (pipe) ghi dữ liệu để gửi lệnh từ Python sang C.
    *   `stdout=subprocess.PIPE`: Mở đường ống đọc dữ liệu để nhận phản hồi từ C về Python.

---

### 2.3. Vòng lặp chạy các kịch bản kiểm thử (Test Cases)
```python
test_suite = get_test_suite()
test_results = []

for tc in test_suite:
    print(f"-> Đang chạy {tc['id']}: {tc['name']}")
```
*   Lấy danh sách kịch bản kiểm thử từ hàm `get_test_suite()`. Mỗi kịch bản là một dictionary chứa các thông tin đầu vào và kết quả kỳ vọng.

---

### 2.4. Đóng gói và bơm dữ liệu vào ECU
```python
# 1. Gọi hàm bên test_automation chế tạo gói tin bẫy lỗi (4 bytes)
packet = create_packet(tc['cmd'], tc['data'], force_wrong_checksum=tc['wrong_cs'])

# 2. Bơm mảng byte thô trực tiếp vào RAM của chương trình C
ecu.stdin.write(packet)
ecu.stdin.flush()  # Ép dòng chảy đẩy dữ liệu sang C lập tức không được giữ lại đệm
```
*   `create_packet`: Đóng gói dữ liệu lệnh (`cmd`, `data`) thành một mảng 4 bytes thô theo định dạng truyền thông được quy ước.
*   `ecu.stdin.write(packet)`: Ghi mảng 4 bytes này vào đường ống `stdin` của tiến trình ECU.
*   `ecu.stdin.flush()`: Bắt buộc đẩy toàn bộ dữ liệu đi ngay lập tức thay vì lưu trữ trong bộ đệm.

---

### 2.5. Nhận phản hồi từ ECU và giải mã
```python
# 3. Đợi nhận ngược lại đúng 2 bytes phản hồi nhị phân thô từ C nhả về
rx_bytes = ecu.stdout.read(2)

# 4. Dùng dao cắt bánh struct.unpack bóc 2 bytes thô ra thành số nguyên học Python
ecu_status, ecu_err = struct.unpack('<BB', rx_bytes)
```
*   `ecu.stdout.read(2)`: Đọc chính xác 2 bytes phản hồi từ `stdout` của ECU (được định nghĩa trong struct `ResponsePacket_t` ở file C).
*   `struct.unpack('<BB', rx_bytes)`: Giải mã 2 bytes thô thành 2 số nguyên không dấu 8-bit tương ứng với `ecu_status` (trạng thái) và `ecu_err` (mã lỗi). Định dạng `<BB`:
    *   `<`: Little-endian (byte thấp trước, byte cao sau).
    *   `B`: Định dạng kiểu dữ liệu `unsigned char` (1 byte).

---

### 2.6. Thẩm định kết quả (Chấm điểm tự động)
```python
if ecu_status == tc['expected_status'] and ecu_err == tc['expected_error']:
    judgment = "PASSED"
    print(f"   [RESULT] OK - ECU đã xử lý Fail-Safe an toàn.")
else:
    judgment = "FAILED"
    print(f"   [RESULT] ALERT! Code C xử lý sai thiết kế an toàn ô tô.")
```
*   So sánh trực tiếp kết quả thực tế nhận được từ ECU (`ecu_status`, `ecu_err`) với kết quả mong đợi trong kịch bản kiểm thử (`tc['expected_status']`, `tc['expected_error']`).
*   Nếu trùng khớp, đánh giá kịch bản là `PASSED` (đạt tiêu chuẩn an toàn). Ngược lại là `FAILED` (có lỗi logic hoặc vi phạm quy tắc Fail-safe bên code C).

---

### 2.7. Dọn dẹp tiến trình và xuất báo cáo
```python
# BƯỚC 3: Ngắt tiến trình con file C một cách lịch sự sau khi test xong
ecu.terminate()
ecu.wait()

# BƯỚC 4: Gọi hàm tạo file báo cáo HTML tự động hóa kết quả
report_path = os.path.join(current_dir, "Test_Report.html")
generate_html_report(test_results, report_path)
```
*   `ecu.terminate()`: Gửi tín hiệu dừng tiến trình mô phỏng ECU.
*   `ecu.wait()`: Đợi tiến trình ECU kết thúc hoàn toàn để tránh hiện tượng tiến trình "ma" (zombie process).
*   `generate_html_report`: Xuất kết quả kiểm thử ra định dạng giao diện HTML trực quan.

---

> [!WARNING]
> ### Điểm cần lưu ý về cấu trúc dữ liệu Test Case
> Trong file [main.py](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/main.py), các khóa truy cập dữ liệu đang được viết là:
> *   `tc['wrong_cs']`
> *   `tc['expected_error']`
>
> Tuy nhiên, trong danh sách test cases định nghĩa ở file [test_automation.py](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/test_automation.py), các khóa này lần lượt là:
> *   `wrong_checksum`
> *   `expected_error_code`
>
> Để chương trình hoạt động trơn tru không gặp lỗi `KeyError`, bạn nên cập nhật chúng sao cho đồng bộ giữa 2 file.
