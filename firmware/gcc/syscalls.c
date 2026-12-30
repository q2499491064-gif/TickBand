/* TickBand, 2026-12-30. newlib-nano console and heap for Cortex-M4. */
#include <errno.h>
#include <stddef.h>
#include <stdint.h>
#include <sys/stat.h>
#include "usart.h"

int _write(int fd, char *data, int len)
{
    (void)fd;
    return HAL_UART_Transmit(&huart1, (uint8_t *)data, (uint16_t)len, 1000) == HAL_OK ? len : -1;
}

void *_sbrk(ptrdiff_t increment)
{
    extern char _end, _heap_limit;
    static char *cursor = &_end;
    char *old = cursor;
    if (increment > &_heap_limit - cursor || increment < &_end - cursor) {
        errno = ENOMEM;
        return (void *)-1;
    }
    cursor += increment;
    return old;
}

int _isatty(int fd) { return fd >= 0 && fd <= 2; }
int _fstat(int fd, struct stat *status)
{
    if (!_isatty(fd)) { errno = EBADF; return -1; }
    status->st_mode = S_IFCHR;
    return 0;
}
int _close(int fd) { (void)fd; errno = EBADF; return -1; }
int _lseek(int fd, int offset, int origin)
{
    (void)fd; (void)offset; (void)origin;
    errno = ESPIPE;
    return -1;
}
int _read(int fd, char *buf, int n)
{
    (void)fd; (void)buf; (void)n;
    errno = ENOSYS;
    return -1;
}

int _getpid(void) { return 1; }
int _kill(int pid, int sig)
{
    (void)pid; (void)sig;
    errno = EINVAL;
    return -1;
}
