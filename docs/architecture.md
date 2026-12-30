# 从按键、传感器到表盘

[返回首页](../README.md) · [编译与验证](build.md)

![OV-Watch 分层架构参考图](images/architecture.png)

图中的 Boot 和 Tasks 分属两个镜像。上电后先执行 Bootloader，进入 APP 后才启动 FreeRTOS。图中的硬件访问层对应 [HWDataAccess](../firmware/TickBand/User/Func/Src/HWDataAccess.c)，通过函数指针连接业务状态和各外设驱动。

## 一帧蓝牙数据怎样进入任务

1. [硬件初始化任务](../firmware/TickBand/User/Tasks/Src/user_HardwareInitTask.c) 调用 `TbRxStart`，USART1 通过普通模式 DMA 接收，关闭半传输通知。
2. HAL 在空闲或缓冲区接满时回调 [HAL_UARTEx_RxEventCallback](../firmware/TickBand/User/Tasks/Src/user_MessageSendTask.c)。接收缓冲区为 64 字节，协议帧上限为 22 字节。合法长度的数据按值复制到深度为 4 的队列，随后重新启动 DMA。中断投递超时为 0，队列满时丢弃新帧并计数。
3. `MessageSendTask` 阻塞等待队列。[tb_parse](../firmware/TickBand/User/Func/Src/tb_protocol.c) 使用显式长度检查前缀、命令和数字，不依赖 C 字符串结束符。校时命令只有在日历有效且允许同步时才写 RTC。
4. `DROPPED` 记录超长、空接收事件及队列满，`REJECTED` 记录语法或日期错误，`UART_ERRORS` 记录 HAL 串口错误和重新启动接收失败。三个计数器均在复位后清零。

一帧只复制 23 字节的队列项，四个槽占 92 字节，另有队列控制块。队列隔离了接收与解析的数据所有权，但不能消除 DMA 重启窗口，也不能处理无限长的连续输入。应按请求和响应节奏发送。

## 系统里的另外三条路径

| 路径 | 关键位置 | 观察点 |
| --- | --- | --- |
| 按键与页面 | [按键扫描](../firmware/TickBand/User/Tasks/Src/user_KeyTask.c) → [页面切换](../firmware/TickBand/User/Tasks/Src/user_ScrRenewTask.c) | 检查短按、长按和返回主页时发送的队列消息 |
| 显示 | [LVGL 显示移植](../firmware/TickBand/Middlewares/LVGL/GUI/porting/lv_port_disp.c) → [SPI DMA 回调](../firmware/TickBand/BSP/LCD/lcd.c) | 两块局部缓冲区各容纳 6,720 个像素，RGB565 合计 26,880 字节。发送结束后通知 `lv_disp_flush_ready` |
| 休眠与唤醒 | [运行模式任务](../firmware/TickBand/User/Tasks/Src/user_RunModeTasks.c) | 进入 STOP 前关闭背光、暂停接收并处理触控。恢复时钟后重新初始化串口并挂接 DMA |

[任务注册表](../firmware/TickBand/User/Tasks/Src/user_TasksInit.c) 列出了应用任务、优先级和栈大小。CMSIS-RTOS2 的 `stack_size` 按字节设置。22 KiB 的 FreeRTOS 堆和 LVGL 内存池用途不同，链接成功后仍需用实机测量最小剩余堆和各任务栈余量。

## 传感器使用边界

[传感器任务](../firmware/TickBand/User/Tasks/Src/user_SensUpdateTask.c) 根据当前页面更新状态。心率路径使用 EM7028，环境页面读取 AHT21。蓝牙查询只取缓存，不会触发即时测量。血氧没有采样实现。EEPROM 继承上游的短记录格式，只保存日号与步数，跨月同一日重启可能误恢复历史记录。
