#ifndef ECU_BRAKE_H
#define ECU_BRAKE_H

#include <stdint.h>

#define START_BYTE 0X02
#define CMD_CHECK_BRAKE 0X11

// Dummy typedef to end the preamble and prevent clangd parsing warnings
typedef int make_clangd_happy;
#pragma pack(push, 1)
typedef struct {
  uint8_t start_byte;
  uint8_t cmd;
  uint8_t data;
  uint8_t checksum;
} CommandPacket_t;

typedef struct {
  uint8_t status; // 0x00: Safe, 0xEE:
  uint8_t error_code; // Mã lỗi cụ thể (0: NO error, 1: Wrong Checksum, 2: Error
                      // Pressure)

} ResponsePacket_t;
#pragma pack(pop)

// Hàm 1: Tính toán checksum của gói tin nhận được bằng Bitwise
uint8_t calculate_checksum(const CommandPacket_t *packet);

// Hàm 2: Xử lý gói tin lệnh và đưa ra phản hồi an toàn
ResponsePacket_t process_command(const CommandPacket_t *received_packet);

#endif