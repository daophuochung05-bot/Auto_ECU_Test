# Hệ thống Kiểm thử ECU Tự động (Automated ECU Testing Engine)

Dự án này là một mô hình giả lập kiểm thử hộp đen nâng cao (Black-box testing) dành cho bộ điều khiển phanh ô tô (**ECU Brake**). Dự án thể hiện khái niệm **Hardware-in-the-Loop (HIL) giả lập** bằng cách tạo luồng giao tiếp nhị phân thời gian thực giữa kịch bản Python (Test Engine) và chương trình mô phỏng nhị phân viết bằng C (ECU Simulator) thông qua đường ống kết nối vào/ra tiêu chuẩn (`stdin`/`stdout`).

---

## 1. Cấu trúc Dự án

```text
Auto_ECU_Test_project/
├── ecu_brake/                 # Trình mô phỏng ECU (Viết bằng C)
│   ├── ecu_brake.c            # Xử lý kiểm tra an toàn phanh và kiểm lỗi
│   ├── ecu_brake.h            # Định nghĩa struct gói tin và cấu hình hệ thống
│   └── main.c                 # Nhận/phản hồi gói tin qua stdin/stdout trong vòng lặp vô hạn
│
├── test_automation/           # Kịch bản tự động hóa kiểm thử (Viết bằng Python)
│   ├── main.py                # Điều phối kiểm thử, gọi Popen, bóc tách nhị phân & thẩm định
│   ├── test_automation.py     # Định nghĩa danh sách Test Cases, tạo gói tin & xuất báo cáo HTML
│   └── explain_main.md        # Hướng dẫn giải thích chi tiết hoạt động của main.py
│
└── README.md                  # Hướng dẫn tổng quan dự án (Tài liệu này)
```

---

## 2. Giao thức Truyền thông (Data Packet Protocol)

ECU C và Kịch bản Python trao đổi thông tin thông qua định dạng gói tin nhị phân nén thô (Packed Structures) để tối ưu hóa bộ nhớ và tốc độ xử lý trong nhúng:

### 2.1. Gói tin Lệnh gửi đi (Command Packet - 4 Bytes)
Được Python đóng gói bằng `struct.pack('<BBBB', ...)` và truyền vào `stdin` của ECU:

| Byte thứ | Trường dữ liệu | Giá trị quy định | Mô tả |
| :---: | :--- | :--- | :--- |
| **0** | `start_byte` | `0x02` | Byte bắt đầu gói tin |
| **1** | `cmd` | `0x11` | Mã lệnh kiểm tra phanh (`CMD_CHECK_BRAKE`) |
| **2** | `data` | `0` đến `255` | Áp lực phanh cần thử nghiệm (đơn vị: Bar) |
| **3** | `checksum` | Khớp bit 8-bit | Tổng của `start_byte` + `cmd` + `data` |

### 2.2. Gói tin Phản hồi nhận về (Response Packet - 2 Bytes)
Được ECU ghi vào `stdout` và Python bóc tách bằng `struct.unpack('<BB', ...)`:

| Byte thứ | Trường dữ liệu | Giá trị quy định | Ý nghĩa trạng thái |
| :---: | :--- | :--- | :--- |
| **0** | `status` | `0x00` (SAFE) hoặc `0xEE` (ERROR) | Đánh giá tổng quan an toàn của ECU |
| **1** | `error_code` | `0` (OK), `1` (Sai Checksum/Mã lệnh), `2` (Áp lực quá ngưỡng) | Mã lỗi chi tiết để debug |

---

## 3. Quy trình Biên dịch và Vận hành Hệ thống

> [!IMPORTANT]
> Đảm bảo bạn đã cài đặt trình biên dịch **`gcc`** (để biên dịch mã nguồn C) và **`python3`** trên máy tính.

### Bước 1: Biên dịch ECU Simulator (C)
Di chuyển terminal tới thư mục gốc của dự án (`Auto_ECU_Test_project/`) và chạy lệnh sau để biên dịch mã nguồn C thành file thực thi:
```bash
gcc ecu_brake/main.c ecu_brake/ecu_brake.c -o test_automation/ecu_brake_sim
```
*Lệnh này sẽ biên dịch chương trình C và đặt file nhị phân `ecu_brake_sim` vào đúng thư mục `test_automation` để Python dễ dàng tìm kiếm.*

### Bước 2: Chạy kịch bản Kiểm thử tự động (Python)
Chuyển hướng terminal vào thư mục `test_automation/` và thực thi file `main.py`:
```bash
cd test_automation
python3 main.py
```

### Bước 3: Xem kết quả hiển thị trên Terminal
Khi chạy, kịch bản Python sẽ tự động khởi chạy ngầm file nhị phân C, nạp lần lượt các Test Cases bẫy lỗi và hiển thị quá trình thẩm định:
```text
====================================================
--- AUTOMATED ECU TESTING ENGINE STARTING ---
====================================================
[INFO] Bắt đầu tự động bắn phá 4 kịch bản kiểm thử lỗi...

-> Đang chạy TC01: Gửi lệnh hợp lệ (Áp lực phanh an toàn < 100)
   [RESULT] OK - ECU đã xử lý Fail-Safe an toàn.
--------------------------------------------------
-> Đang chạy TC02: Báo lỗi: Gửi sai mã toán tử Checksum
   [RESULT] OK - ECU đã xử lý Fail-Safe an toàn.
--------------------------------------------------
...
====================================================
--- QUÁ TRÌNH AUTOMATION TEST HOÀN THÀNH XUẤT SẮC ---
====================================================
```

### Bước 4: Kiểm tra Báo cáo HTML
Hệ thống sẽ tạo ra một file báo cáo trực quan có tên [Test_Report.html](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/Test_Report.html) nằm tại thư mục `test_automation/`. 
Bạn hãy click chuột phải vào file và chọn **Open with Web Browser** để quan sát bảng đánh giá kết quả kiểm thử định dạng màu trực quan (Đỏ/Xanh).

---

## 4. Các kịch bản thử nghiệm mặc định (Test Cases Suite)

Hệ thống được thiết kế mặc định với 4 kịch bản nhằm bẫy các lỗi phổ biến trên đường truyền hoặc hành vi lỗi của driver:
1. **TC01 (Hợp lệ):** Gửi áp lực phanh an toàn (50 Bar). Kết quả mong đợi: `SAFE` (0x00), không lỗi (0).
2. **TC02 (Lỗi Checksum):** Cố tình làm sai lệch tổng Checksum truyền tải. Kết quả mong đợi: `ERROR` (0x0EE), mã lỗi 1.
3. **TC03 (Vượt ngưỡng an toàn):** Gửi áp lực phanh quá cao (150 Bar, ngưỡng tối đa là 100 Bar). Kết quả mong đợi: `ERROR` (0x0EE), mã lỗi 2.
4. **TC04 (Sai mã lệnh hệ thống):** Gửi mã lệnh không được đăng ký trước (ví dụ `0x99` thay vì `0x11`). Kết quả mong đợi: `ERROR` (0x0EE), mã lỗi 1.

---

> [!TIP]
> ### Lưu ý sửa lỗi Đồng bộ Khóa dữ liệu (Key Mismatch)
> *   Để tránh gặp lỗi `KeyError` khi chạy chương trình do sự khác nhau trong cách định nghĩa khóa của file `main.py` và `test_automation.py` (`wrong_cs` vs `wrong_checksum` & `expected_error` vs `expected_error_code`), hãy đọc hướng dẫn khắc phục cụ thể được ghi tại file [explain_main.md](file:///run/media/hungdp/New%20Volume/Coding/Auto_ECU_Test_project/test_automation/explain_main.md#diem-can-luu-y-ve-cau-truc-du-lieu-test-case).
