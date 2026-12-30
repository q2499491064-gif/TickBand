/* TickBand | GPL-3.0 | 2026-12-30 */
#include "tb_protocol.h"
#include <string.h>

static uint8_t pair(const uint8_t *p)
{
    return (uint8_t)((p[0] - '0') * 10 + p[1] - '0');
}

static int valid_date(const TbDateTime *t)
{
    static const uint8_t days[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    unsigned limit;
    if (t->month < 1 || t->month > 12 || t->day < 1) return 0;
    limit = days[t->month - 1];
    /* All supported years are in 2000..2099. */
    if (t->month == 2 && t->year % 4 == 0) ++limit;
    return t->day <= limit && t->hour < 24 && t->minute < 60 && t->second < 60;
}

TbCommand tb_parse(const uint8_t *data, size_t len, TbDateTime *out)
{
    size_t i;
    TbDateTime t;
    if (!data || len < 2 || len > TB_FRAME_MAX) return TB_INVALID;
    if (data[len - 1] == '\n') --len;
    if (len && data[len - 1] == '\r') --len;
    if (len < 2) return TB_INVALID;
    if (memcmp(data, "TB", 2) && memcmp(data, "OV", 2)) return TB_INVALID;
    if (len == 2) return TB_PING;
    if (len == 10 && !memcmp(data + 2, "+VERSION", 8)) return TB_VERSION_QUERY;
    if (len == 7 && !memcmp(data + 2, "+SEND", 5)) return TB_SEND;
    if (len == 9 && !memcmp(data + 2, "+STATUS", 7)) return TB_STATUS;
    if (len != 20 || !out || memcmp(data + 2, "+ST=20", 6)) return TB_INVALID;
    for (i = 8; i < 20; ++i) {
        if (data[i] < '0' || data[i] > '9') return TB_INVALID;
    }
    t.year = pair(data + 8);
    t.month = pair(data + 10);
    t.day = pair(data + 12);
    t.hour = pair(data + 14);
    t.minute = pair(data + 16);
    t.second = pair(data + 18);
    if (!valid_date(&t)) return TB_INVALID;
    *out = t;
    return TB_SET_TIME;
}
