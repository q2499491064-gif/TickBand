/* TickBand | GPL-3.0 | 2026-12-30 */
#ifndef TB_PROTOCOL_H
#define TB_PROTOCOL_H
#include <stddef.h>
#include <stdint.h>

#define TB_FRAME_MAX 22U  /* two-character prefix, +ST=, 14 digits, CRLF */

typedef struct {
    uint8_t year, month, day, hour, minute, second;
} TbDateTime;

typedef enum {
    TB_INVALID, TB_PING, TB_VERSION_QUERY, TB_SEND, TB_STATUS, TB_SET_TIME
} TbCommand;

/* No terminating NUL required. Output changes only for a successful TB_SET_TIME. */
TbCommand tb_parse(const uint8_t *data, size_t len, TbDateTime *out);
#endif
