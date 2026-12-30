# 硬件资料索引

[返回首页](../README.md) · [构建与分区](build.md)

硬件沿用 OV-Watch V2.4 设计。固件基线为 2.4.5，TickBand 自身版本为 0.1.0。三者分别描述板型、上游软件和本仓库的修改版本。

| 资源 | 用途 |
| --- | --- |
| [原理图、EDA 工程、核心板与背板 Gerber](https://github.com/No-Chicken/OV-Watch/tree/9b5806531214b50e4d039498f875b0f1b48808ed/Hardware) | 对照供电、排线、调试口和引脚，核对 2024 年 5 月的设计归档 |
| [立创开源硬件项目](https://oshwhub.com/no_chicken/zhi-neng-shou-biao-OV-Watch_V2.2) | 查阅项目附件、配件和结构资料，使用时核对具体版次 |
| [资料收集](https://no-chicken.com/content/OV-Watch/1.资料收集.html) · [软件架构](https://no-chicken.com/content/OV-Watch/4.软件框架.html) | 对照原始设计、接线和软件流程 |

## 外设与源码

| 外设 | 作用 | 入口 |
| --- | --- | --- |
| STM32F411CE、ST7789 | 240 × 280 显示，SPI1 DMA 刷新 | [LCD](../firmware/TickBand/BSP/LCD) |
| MPU6050 | 姿态、抬腕和计步 | [IMU](../firmware/TickBand/BSP/MPU6050) |
| EM7028、AHT21 | 心率信号与温湿度 | [EM7028](../firmware/TickBand/BSP/EM7028) · [AHT21](../firmware/TickBand/BSP/AHT21) |
| BL24C02 | 保存设置和步数 | [EEPROM](../firmware/TickBand/BSP/BL24C02) |
| 蓝牙串口模块 | APP 命令、Bootloader 升级 | [模块控制](../firmware/TickBand/BSP/KT6328) · [Ymodem](../firmware/TickBand_Boot/Ymodem) |

展示图来自本次整理提供的整机、板卡、界面和架构素材。图片说明参考设计与交互，不用于认定照片中的板卡修订号或当前固件的实测性能。
