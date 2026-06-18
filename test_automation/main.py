import subprocess
import struct
import os
import webbrowser
# Nhập các hàm và suite kiểm thử từ file test_automation.py kế bên vào
from test_automation import create_packet, get_test_suite, generate_html_report

def main():
    print("====================================================")
    print("--- AUTOMATED ECU TESTING ENGINE STARTING ---")
    print("====================================================")

    # Đường dẫn trỏ tới file nhị phân C đã biên dịch
    # Sử dụng os.path để an toàn tuyệt đối về thư mục chạy trên Terminal
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Giả sử file thực thi C nằm cùng thư mục hoặc ở thư mục cha
    ecu_path = os.path.join(current_dir, "../ecu_firmware/ecu_brake_sim")

    if not os.path.exists(ecu_path):
        # Thử tìm ở thư mục hiện tại nếu em gom chung một chỗ
        ecu_path = "./ecu_brake_sim"

    try:
        # BƯỚC 1: Khởi chạy ngầm file C và mở cổng kết nối 2 chiều nhị phân thô
        ecu = subprocess.Popen([ecu_path],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    except FileNotFoundError:
        print(f"[ERROR] Không tìm thấy file thực thi ECU tại: {ecu_path}")
        print("Vui lòng chạy lệnh biên dịch bên C trước: gcc main.c ecu_brake.c -o ecu_brake_sim")
        return

    test_suite = get_test_suite()
    test_results = []

    print(f"[INFO] Bắt đầu tự động bắn phá {len(test_suite)} kịch bản kiểm thử lỗi...\n")

    # BƯỚC 2: Vòng lặp duyệt qua từng Test Case để thực thi tự động
    for tc in test_suite:
        print(f"-> Đang chạy {tc['id']}: {tc['name']}")

        # 1. Gọi hàm bên test_automation chế tạo gói tin bẫy lỗi (4 bytes)
        packet = create_packet(tc['cmd'], tc['data'], force_wrong_checksum=tc['wrong_checksum'])

        # 2. Bơm mảng byte thô trực tiếp vào RAM của chương trình C
        ecu.stdin.write(packet)
        ecu.stdin.flush()  # Ép dòng chảy đẩy dữ liệu sang C lập tức không được giữ lại đệm

        # 3. Đợi nhận ngược lại đúng 2 bytes phản hồi nhị phân thô từ C nhả về
        rx_bytes = ecu.stdout.read(2)

        # 4. Dùng dao cắt bánh struct.unpack bóc 2 bytes thô ra thành số nguyên học Python
        ecu_status, ecu_err = struct.unpack('<BB', rx_bytes)

        # 5. Logic chấm điểm tự động (Thẩm định tính an toàn an ninh của code C)
        if ecu_status == tc['expected_status'] and ecu_err == tc['expected_error_code']:
            judgment = "PASSED"
            print(f"   [RESULT] OK - ECU đã xử lý Fail-Safe an toàn.")
        else:
            judgment = "FAILED"
            print(f"   [RESULT] ALERT! Code C xử lý sai thiết kế an toàn ô tô.")

        # Lưu lại nhật ký chạy để chuẩn bị đúc report
        test_results.append({
            "id": tc["id"],
            "name": tc["name"],
            "cmd": tc["cmd"],
            "data": tc["data"],
            "ecu_status": ecu_status,
            "ecu_err": ecu_err,
            "result": judgment
        })
        print("-" * 50)

    # BƯỚC 3: Ngắt tiến trình con file C một cách lịch sự sau khi test xong
    ecu.terminate()
    ecu.wait()

    # BƯỚC 4: Gọi hàm tạo file báo cáo HTML tự động hóa kết quả
    report_path = os.path.join(current_dir, "Test_Report.html")
    generate_html_report(test_results, report_path)

    # Tự động gọi Trình duyệt mở file báo cáo lên
    webbrowser.open('file://' + os.path.abspath(report_path))
    
    print("\n====================================================")
    print("--- QUÁ TRÌNH AUTOMATION TEST HOÀN THÀNH XUẤT SẮC ---")
    print("====================================================")

if __name__ == "__main__":
    main()