# TickBand

基于 **STM32F411、FreeRTOS 和 LVGL** 的智能手环终端系统。表盘通过 SPI DMA 刷新，蓝牙串口支持读取传感器缓存、校时和查询接收状态。Bootloader 独立于主应用，通过 Ymodem 接收固件。

<p align="center">
  <img src="docs/images/device.png" width="48%" alt="手环装配后连接充电线的外观">
  <img src="docs/images/board.png" width="48%" alt="主板、屏幕排线与调试排针">
</p>

[系统架构](docs/architecture.md) · [编译与上板检查](docs/build.md) · [蓝牙命令](#蓝牙命令) · [来源与许可](NOTICE.md)

## TickBand 改了什么

TickBand 是 [@q2499491064-gif](https://github.com/q2499491064-gif) 基于 [No-Chicken / OV-Watch 2.4.5](https://github.com/No-Chicken/OV-Watch/tree/9b5806531214b50e4d039498f875b0f1b48808ed) 重新整理的学习与二次开发版本。PCB、外设驱动、LVGL 页面和 IAP 框架沿用上游设计。仓库从[源码导入提交](https://github.com/q2499491064-gif/TickBand/commit/18405118c033bdbdcd80947c5cbc715b8e8e85f2)开始记录本次重建。

| 改动 | 解决的问题 | 代码 |
| --- | --- | --- |
| 串口按帧入队 | DMA 重新接收时，上一帧可能还没被任务读取。现在中断按实际长度复制数据，任务从队列取出独立副本 | [接收任务](firmware/TickBand/User/Tasks/Src/user_MessageSendTask.c) |
| 校时与诊断 | 按长度解析命令，校验日期、时间和同步开关。可查询丢帧、拒收及串口错误次数 | [解析器](firmware/TickBand/User/Func/Src/tb_protocol.c) · [测试](tests/test_protocol.py) |
| 可复现构建 | 保留 Keil 项目，新增 GNU Arm 构建。统一 APP 向量表地址，检查镜像容量、栈顶和复位入口 | [构建脚本](tools/build.py) · [链接脚本](firmware/gcc/stm32f411.ld) |
| 温湿度 | 主页和环境页共用采样校验。修正 AHT21 状态位判断和负温度换算 | [采样任务](firmware/TickBand/User/Tasks/Src/user_SensUpdateTask.c) · [AHT21](firmware/TickBand/BSP/AHT21/AHT21.c) |
| 显示与状态 | 两个工程共用版本信息。血氧功能未接通，界面显示不支持，串口返回 `N/A`，不再显示固定的 99% | [版本定义](firmware/tickband.h) · [关于页](firmware/TickBand/User/GUI_App/Screens/Src/ui_AboutPage.c) |

## 快速开始

需要 Python 3.10+、主机 C 编译器和带 newlib-nano 的 `arm-none-eabi-gcc`。Windows 使用已配置 MSVC 的开发者命令提示符运行主机测试。

```sh
git clone https://github.com/q2499491064-gif/TickBand.git
cd TickBand
python tests/test_protocol.py
python tools/prepare.py
python tools/build.py
```

主机测试可单独运行。完整 APP 依赖上游 eMPL 和 GUI 字模，准备脚本按固定提交获取 21 个文件并核对 SHA-256。使用前请查看[第三方许可说明](NOTICE.md)。仅编译引导程序可直接运行 `python tools/build.py --target TickBand_Boot`。

**验证范围**　已在 Windows 上通过主机协议测试和两个 ARM 镜像的交叉编译。当前版本尚未完成实机烧录、休眠电流测量、蓝牙升级与传感器复测。实物和界面图展示参考硬件及页面布局。

## 蓝牙命令

APP 使用 USART1，115200、8N1。打开蓝牙后一次发送一条 ASCII 命令，等待回复或留出串口空闲间隔。保留上游 `OV` 输入前缀，示例使用 `TB`。

| 发送 | 返回或行为 |
| --- | --- |
| `TB` | `OK` |
| `TB+VERSION` | `VERSION=V0.1.0` |
| `TB+STATUS` | `DROPPED`、`REJECTED`、`UART_ERRORS` 三个累计计数 |
| `TB+SEND` | 读取 RTC、温湿度、心率和步数缓存。未取得的温湿度和心率返回 `N/A` |
| `TB+ST=20280229153000` | 开启同步后将 RTC 设为 2028 年 2 月 29 日 15 时 30 分，返回 `TIMESETOK`。关闭同步时返回 `SYNC_DISABLED` |

校时格式为 `YYYYMMDDhhmmss`，范围为 2000 至 2099 年。非法日期或无法识别的命令不会写入 RTC，可通过 `TB+STATUS` 查看拒收次数。协议按一次接收事件处理一条命令，未实现任意串流的分包重组。传感器数值来自最近一次缓存，不能据此判断采样时间。

## 界面预览

<p align="center">
  <img src="docs/images/screens.png" width="500" alt="表盘、快捷开关、菜单、日历、卡包、设置、秒表、心率与指南针界面">
</p>

九宫格展示 LVGL 页面风格。卡包界面不代表 V2.4 硬件具有 NFC 功能，图中数值也不作为本次构建的测量结果。

## 硬件与资料

- [硬件资料索引](docs/hardware.md) 提供原理图、EDA 工程、Gerber、手册和版本对应关系。
- [OV-Watch 手册](https://no-chicken.com/content/OV-Watch/intro.html) · [立创开源硬件](https://oshwhub.com/no_chicken/zhi-neng-shou-biao-OV-Watch_V2.2) · [上游仓库](https://github.com/No-Chicken/OV-Watch)
- TickBand 修改沿用 [GPL v3](LICENSE)，各组件保留原有的著作权和许可。
