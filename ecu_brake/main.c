#include "ecu_brake.h"
#include <stdio.h>

int main() {
  CommandPacket_t received_packet;
  ResponsePacket_t response;

  // Vòng lặp giả lập ECU luôn hoạt động, liên tục chạy kịch bản kiểm tra
  while (1) {

    // Nhận 4 bytes nhị phân từ Pytho, nạp thẳng vào Struct
    size_t bytes_read =
        fread(&received_packet, 1, sizeof(CommandPacket_t), stdin);

    if (bytes_read == sizeof(CommandPacket_t)) {

      // Giao gói tin vào xử lý thẩm định an toàn
      response = process_command(&received_packet);

      // Lấy 2 byte kết quả từ Struct Respone, gửi về Python qua stdout
      fwrite(&response, 1, sizeof(ResponsePacket_t), stdout);

      // Đẩy dữ liệu ra màn hình ngay lập tức
      fflush(stdout);
    }
  }
}