#include "ecu_brake.h"

uint8_t calculate_checksum(const CommandPacket_t *packet) {
  return (packet->start_byte + packet->cmd + packet->data) & 0xFF;
}

ResponsePacket_t process_command(const CommandPacket_t *received_packet) {
  ResponsePacket_t response = {0x00, 0};

  // Kiểm tra Chốt chặn 1: Sai Start Byte
  if (received_packet->start_byte != START_BYTE) {
    response.status = 0xEE;
    response.error_code = 1;
    return response;
  }

  // Kiểm tra Chốt chặn 2: Sai Checksum
  if (received_packet->checksum != calculate_checksum(received_packet)) {
    response.status = 0xEE;
    response.error_code = 1;
    return response;
  }

  // Kiểm tra Chốt chặn 3: Kiểm tra tính hợp lệ của dữ liệu (cmd, data)
  if (received_packet->cmd != CMD_CHECK_BRAKE) {
    response.status = 0xEE;  // Chuyển sang trạng thái nguy hiểm lập tức!
    response.error_code = 1; // Báo lỗi sai Command gói tin
    return response;         // Thoát hàm luôn, không chạy xuống dưới nữa
  }

  if (received_packet->data > 100) {
    response.status =
        0xEE; // Vượt ngưỡng 100 Bar -> Kích hoạt Fail-safe nguy hiểm
    response.error_code = 2; // Mã lỗi: Quá tải áp lực phanh
  } else {
    response.status = 0x00; // Dưới 100 Bar -> SAFE hoàn hảo
    response.error_code = 0;
  }

  return response;
}
