# TickBand · 智能手环终端系统

个人项目 · [@q2499491064-gif](https://github.com/q2499491064-gif)　|　STM32F411 · FreeRTOS · LVGL

TickBand 在表盘上显示步数、心率、温湿度和电量。用户可以抬腕亮屏，通过蓝牙读取数据、同步时间，或进入引导程序更新固件。

FreeRTOS 负责任务调度，LVGL 通过 SPI DMA 和双缓冲刷新屏幕。蓝牙串口按帧接收命令，处理任务从消息队列取出数据并校验。设备空闲时先降低背光亮度，再进入 STOP 模式。

<p align="center">
  <img src="docs/images/device.png" width="48%" alt="手环装配后连接充电线的外观">
  <img src="docs/images/board.png" width="48%" alt="主板、屏幕排线与调试排针">
</p>

[硬件工程](hardware/README.md) · [接口与调试](docs/hardware.md) · [系统架构](docs/architecture.md) · [界面预览](#界面预览) · [蓝牙命令](#蓝牙命令) · [编译与上板检查](docs/build.md) · [来源与许可](NOTICE.md)

## 硬件设计

核心板 H5 和背板 H2 通过 9 个焊点相连。核心板提供 3.3 V 电源，通过 I²C 读取背板上的传感器，通过 USART1 与蓝牙模块通信。

| 板卡 | 主要电路 | 原理图 | 制板文件 |
| --- | --- | --- | --- |
| 核心板 | STM32F411、锂电池充电、升降压供电、显示与触控、EEPROM | [Core · 1 页](hardware/drawings/TickBand-Core-2026.pdf) | [Core Gerber](hardware/gerber/Gerber_Core_2024-05-26.zip?raw=true) |
| 背板 | 运动、气压、磁场、温湿度和心率传感器，充电触点与蓝牙模块 | [Back · 3 页](hardware/drawings/TickBand-Back-2026.pdf) | [Back Gerber](hardware/gerber/Gerber_Back_2024-05-26.zip?raw=true) |

[下载立创 EDA 专业版工程](hardware/eda/OV-Watch_V2.4_LCProject_2024-05-25.epro?raw=true) · [板间引脚对照](docs/hardware.md#板间连接) · [元件位号表](hardware/components.csv) · [引脚网络表](hardware/nets.csv)

## 界面预览

<p align="center">
  <img src="docs/images/screens.png" width="500" alt="表盘、快捷开关、菜单、日历、卡包、设置、秒表、心率与指南针界面">
</p>

界面示例涵盖表盘、快捷设置、计时和传感器页面。图中读数仅作展示，V2.4 硬件不支持 NFC。

## 蓝牙命令

APP 使用 USART1，115200、8N1。打开蓝牙后一次发送一条 ASCII 命令，等待回复或留出串口空闲间隔。命令使用 `TB` 前缀，兼容 `OV` 前缀。

| 发送 | 返回或行为 |
| --- | --- |
| `TB` | `OK` |
| `TB+VERSION` | `VERSION=V0.1.0` |
| `TB+STATUS` | `DROPPED`、`REJECTED`、`UART_ERRORS` 三个累计计数 |
| `TB+SEND` | 读取 RTC、温湿度、心率和步数缓存。未取得的温湿度和心率返回 `N/A` |
| `TB+ST=20280229153000` | 开启同步后将 RTC 设为 2028 年 2 月 29 日 15 时 30 分，返回 `TIMESETOK`。关闭同步时返回 `SYNC_DISABLED` |

校时格式为 `YYYYMMDDhhmmss`，范围为 2000 至 2099 年。非法日期或无法识别的命令不会写入 RTC，可通过 `TB+STATUS` 查看拒收次数。协议按一次接收事件处理一条命令，未实现任意串流的分包重组。传感器数值来自最近一次缓存，不能据此判断采样时间。

## 快速开始

需要 Python 3.10+、主机 C 编译器和带 newlib-nano 的 `arm-none-eabi-gcc`。Windows 使用已配置 MSVC 的开发者命令提示符运行主机测试。

```sh
git clone https://github.com/q2499491064-gif/TickBand.git
cd TickBand
python tests/test_protocol.py
python tools/prepare.py
python tools/build.py
```

主机测试可单独运行。完整 APP 依赖 eMPL 和 GUI 字模，准备脚本按固定提交获取 21 个文件并核对 SHA-256。使用前请查看[第三方许可说明](NOTICE.md)。仅编译引导程序可直接运行 `python tools/build.py --target TickBand_Boot`。

**验证范围**　已通过 6 组[主机协议测试](tests/test_protocol.py)，并在 Windows 和 [GitHub Actions](https://github.com/q2499491064-gif/TickBand/actions/workflows/firmware.yml) 上完成 Bootloader 与 APP 的交叉编译。当前版本的实机烧录、休眠电流、蓝牙升级和传感器采集仍待上板验证。

## 来源与许可

硬件设计与基础固件来自 No-Chicken 的 OV-Watch。项目采用 [GPL v3](LICENSE)，各组件的作者与许可见 [NOTICE](NOTICE.md)。
