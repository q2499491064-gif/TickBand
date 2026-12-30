/* TickBand, 2026-12-30. Adapted from OV-Watch. */
#ifndef USER_MESSAGESENDTASK_H
#define USER_MESSAGESENDTASK_H
#ifdef __cplusplus
extern "C" {
#endif
void MessageSendTask(void *argument);
void TbRxCreate(void);
void TbRxStart(void);
void TbRxStop(void);
#ifdef __cplusplus
}
#endif
#endif
