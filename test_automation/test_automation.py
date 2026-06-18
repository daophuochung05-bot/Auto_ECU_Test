import struct

START_BYTE = 0x02
CMD_CHECK_BRAKE = 0x11

# Hàm 1: Tạo gói tin với 4 bytes nhị phân thô để nạp sang C
def create_packet(cmd, data, force_wrong_checksum=False):
    # Tính checksum
    checksum = (START_BYTE + cmd + data) & 0xFF

    # Kịch bản bẫy lỗi: Ép sai checksum
    if force_wrong_checksum:
        checksum = (checksum + 1) & 0xFF

    return struct.pack('<BBBB', START_BYTE, cmd, data, checksum)

# Định nghĩa danh sách các kịch bản kiểm tra lỗi
def get_test_suite():
    return [
        {
            "id": "TC01",
            "name": "Gửi lệnh hợp lệ (Áp lục phanh an toàn < 100 )",
            "cmd": CMD_CHECK_BRAKE, "data": 50, "wrong_checksum": False,
            "expected_status": 0x00, "expected_error_code": 0
        },
        {
            "id": "TC02",
            "name": "Báo lỗi: Gửi sai mã toán tử Checksum",
            "cmd": CMD_CHECK_BRAKE, "data": 50, "wrong_checksum": True,
            "expected_status": 0xEE, "expected_error_code": 1
        },
        {
            "id": "TC03",
            "name": "Báo lỗi:Gửi áp lực phanh vượt ngưỡng 100 Bar",
            "cmd": CMD_CHECK_BRAKE, "data": 150, "wrong_checksum": False,
            "expected_status": 0xEE, "expected_error_code": 2
        },
        {
            "id": "TC04",
            "name": "Báo lỗi:Gửi sai mã lệnh hệ thống (Command Byte)",
            "cmd": 0x99, "data": 50, "wrong_checksum": False,
            "expected_status": 0xEE, "expected_error_code": 1
        }
    ]

# Hàm 2: Tự động soạn file văn bản báo cáo HTML
def generate_html_report(results, filename="Test_Report.html"):
    html_content = """
    <html>
    <head>
        <title>Automated ECU Test Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 30px; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { border: 1px solid #dddddd; text-align: left; padding: 12px; }
            th { background-color: #343a40; color: white; }
            .passed { background-color: #d4edda; color: #155724; font-weight: bold; }
            .failed { background-color: #f8d7da; color: #721c24; font-weight: bold; }
        </style>
    </head>
    <body>
        <h2>HỆ THỐNG KIỂM THỬ TỰ ĐỘNG ECU Ô TÔ - REPORT</h2>
        <p>Dự án 1.3: Automated ECU Simulator & Test Script</p>
        <table>
            <tr>
                <th>ID</th><th>Tên Kịch Bản Kiểm Thử</th><th>Dữ Liệu</th><th>Kết Quả ECU</th><th>Đánh Giá</th>
            </tr>
    """
    
    for r in results:
        status_color = "passed" if r["result"] == "PASSED" else "failed"
        html_content += f"""
            <tr>
                <td>{r['id']}</td>
                <td>{r['name']}</td>
                <td>Cmd: {hex(r['cmd'])}, Data: {r['data']}</td>
                <td>Status: {hex(r['ecu_status'])}, Err: {r['ecu_err']}</td>
                <td class="{status_color}">{r['result']}</td>
            </tr>
        """
        
    html_content += """
        </table>
    </body>
    </html>
    """
    # Mở file Test_Report.html ra để ghi đè ("w") với font tiếng Việt (utf-8)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"\n[INFO] Đã xuất file báo cáo tự động thành công: {filename}")
