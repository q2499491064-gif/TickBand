/* TickBand, 2026-12-30. UART command task adapted from No-Chicken/OV-Watch. */
#include "user_MessageSendTask.h"
#include "user_TasksInit.h"
#include "tb_protocol.h"
#include "usart.h"
#include "rtc.h"
#include "ui_DateTimeSetPage.h"
#include "HWDataAccess.h"
#include "../../../../tickband.h"
#include <stdio.h>
#include <string.h>

typedef struct {
    uint8_t size;
    uint8_t data[TB_FRAME_MAX];
} RxFrame;

static osMessageQueueId_t rx_queue;
static uint8_t dma_buffer[64];
static volatile uint8_t listening;
static volatile uint32_t dropped, uart_errors;
static uint32_t rejected;

void TbRxCreate(void)
{
    rx_queue = osMessageQueueNew(4, sizeof(RxFrame), NULL);
    if (!rx_queue) Error_Handler();
}

static void arm_rx(void)
{
    /* Normal DMA mode. A half-transfer is not a frame boundary. */
    if (HAL_UARTEx_ReceiveToIdle_DMA(&huart1, dma_buffer, sizeof(dma_buffer)) == HAL_OK)
        __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);
    else
        ++uart_errors;
}

void TbRxStart(void)
{
    listening = 1;
    arm_rx();
}

void TbRxStop(void)
{
    listening = 0;
    HAL_UART_AbortReceive(&huart1);
}

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *uart, uint16_t size)
{
    RxFrame frame = {0};
    if (uart != &huart1 || !listening) return;
    if (size > 0 && size <= TB_FRAME_MAX) {
        frame.size = (uint8_t)size;
        memcpy(frame.data, dma_buffer, size);
        /* Copy by value before DMA can overwrite the buffer. Never block in an ISR. */
        if (osMessageQueuePut(rx_queue, &frame, 0, 0) != osOK) ++dropped;
    } else {
        ++dropped;
    }
    arm_rx();
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *uart)
{
    if (uart != &huart1 || !listening) return;
    ++uart_errors;
    if (uart->RxState == HAL_UART_STATE_READY) arm_rx();
}

static void send_snapshot(void)
{
    RTC_TimeTypeDef time;
    RTC_DateTypeDef date;
    HAL_RTC_GetTime(&hrtc, &time, RTC_FORMAT_BIN);
    HAL_RTC_GetDate(&hrtc, &date, RTC_FORMAT_BIN);
    printf("data:%2d-%02d\r\n", date.Month, date.Date);
    printf("time:%02d:%02d:%02d\r\n", time.Hours, time.Minutes, time.Seconds);
    if (!HWInterface.AHT21.ConnectionError && HWInterface.AHT21.sample_valid) {
        printf("humidity:%d%%\r\n", (int)HWInterface.AHT21.humidity);
        printf("temperature:%d\r\n", (int)HWInterface.AHT21.temperature);
    } else {
        printf("humidity:N/A\r\ntemperature:N/A\r\n");
    }
    if (!HWInterface.HR_meter.ConnectionError && HWInterface.HR_meter.HrRate)
        printf("Heart Rate:%d bpm\r\n", HWInterface.HR_meter.HrRate);
    else
        printf("Heart Rate:N/A\r\n");
    printf("SPO2:N/A\r\n");
    if (!HWInterface.IMU.ConnectionError)
        printf("Step today:%d\r\n", HWInterface.IMU.Steps);
    else
        printf("Step today:N/A\r\n");
}

void MessageSendTask(void *argument)
{
    RxFrame frame;
    TbDateTime t;
    uint8_t active = 0;
    (void)argument;
    for (;;) {
        TbCommand cmd;
        if (osMessageQueueGet(rx_queue, &frame, NULL, osWaitForever) != osOK) continue;
        cmd = tb_parse(frame.data, frame.size, &t);
        /* Ignore module banners and noise without keeping the display awake. */
        if (cmd == TB_INVALID) {
            ++rejected;
            continue;
        }
        osMessageQueuePut(IdleBreak_MessageQueue, &active, 0, 0);
        switch (cmd) {
        case TB_PING:
            printf("OK\r\n");
            break;
        case TB_VERSION_QUERY:
            printf("VERSION=V" TB_VERSION "\r\n");
            break;
        case TB_SEND:
            send_snapshot();
            break;
        case TB_STATUS:
            printf("DROPPED=%lu REJECTED=%lu UART_ERRORS=%lu\r\n",
                   (unsigned long)dropped, (unsigned long)rejected, (unsigned long)uart_errors);
            break;
        case TB_SET_TIME:
            if (!ui_APPSy_EN) {
                printf("SYNC_DISABLED\r\n");
                break;
            }
            RTC_SetDate(t.year, t.month, t.day);
            RTC_SetTime(t.hour, t.minute, t.second);
            printf("TIMESETOK\r\n");
            break;
        default:
            break;
        }
    }
}
