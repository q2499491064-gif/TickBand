# TickBand 硬件与调试

[项目首页](../README.md) · [EDA 工程与 Gerber](../hardware/README.md) · [核心板原理图](../hardware/drawings/TickBand-Core-2026.pdf) · [背板原理图](../hardware/drawings/TickBand-Back-2026.pdf) · [元件表](../hardware/components.csv) · [网络表](../hardware/nets.csv)

硬件采用 OV-Watch V2.4 双板方案。下面按电源、板间信号和外设三个部分说明电路与 TickBand 固件的对应关系。引脚来自原理图、PCB 网络和驱动配置，调试项仍需在实物上验证。

## 供电与电量采样

核心板 H1 引入充电输入，H2 连接电池。U4（TP4056M）负责充电，U5（TPS63020DSJR）提供 3.3 V 电源。PA3 通过 `POWER_EN` 参与电源保持，PA2 读取 `CHARG` 状态。

核心板 R23、R24 均标注 1 MΩ，中点 `BAT_DET` 接 PA1。按图纸标称值，采样点电压是电池端电压的一半。[电源驱动](../firmware/TickBand/BSP/POWER/power.c)按 `ADC 读数 × 2 × 3.3 / 4096` 估算电池电压。比对万用表读数时，需要同时考虑参考电压、分压电阻误差和 ADC 采样时间。

## 板间连接

核心板 **H5** 对应背板 **H2**。下表按端子编号排列。核心板上另一个同名的 H2 是电池接口。

| 编号 | Core H5 | Back H2 | 主控引脚和用途 |
| --- | --- | --- | --- |
| 1 | GND | GND | 公共地 |
| 2 | SENSOR_INT | MPU6050_INT | PB12，运动传感器中断 |
| 3 | SENSOR_SDA | AHT_SDA | PB13，传感器共享数据线 |
| 4 | SENSOR_SCL | AHT_SCL | PB14，传感器共享时钟线 |
| 5 | LED_EN | LED_EN | PB15，心率采集光源使能 |
| 6 | BLE_EN | BLE_EN | PA8，控制背板 U3 的蓝牙供电通路 |
| 7 | USART1_TX | BLE_RX | PA9，主控发送到蓝牙模块 |
| 8 | USART1_RX | BLE_TX | PA10，主控接收蓝牙数据 |
| 9 | 3V3 | 3V3 | 3.3 V 电源 |

背板第 1 页将 MPU6050、SPL06-001、LSM303DLHC、AHT21 和 EM7028 接到同一组 I²C 信号，PCB 网络名采用 `AHT_SDA` 和 `AHT_SCL`。R1、R2 各用 4.7 kΩ 上拉。屏幕触控与 EEPROM 各有单独的 GPIO 模拟 I²C 总线。

## 接口与固件

| 接口 | 信号与检查点 | 代码入口 |
| --- | --- | --- |
| SWD 调试 | 核心板 H4 从 1 到 4 依次为 3V3、SWDIO、GND、SWCLK。SWDIO 接 PA13，SWCLK 接 PA14 | [芯片配置](../firmware/TickBand/TickBand.ioc) |
| LCD | X2 的 9、10 脚对应 PB5 MOSI、PB3 SCK。PB7 复位、PB8 片选、PB9 数据与命令选择，PB0 控制背光 | [SPI1](../firmware/TickBand/Core/Src/spi.c) · [LCD](../firmware/TickBand/BSP/LCD/lcd_init.h) |
| 触控 | PB4 和 PB6 分别为 SDA、SCL，PA15 复位。LVGL 定期读取触点 | [CST816](../firmware/TickBand/BSP/TOUCH/CST816.c) · [输入回调](../firmware/TickBand/Middlewares/LVGL/GUI/porting/lv_port_indev.c) |
| EEPROM | 核心板 U6 使用 PA11 作为 SDA，PA12 作为 SCL，保存设置与步数 | [BL24C02](../firmware/TickBand/BSP/BL24C02/BL24C02.c) |
| 传感器 | 背板 U4 负责姿态与计步，U5 测气压，U6 采集磁场，U7 采集心率信号，U8 测温湿度 | [采样任务](../firmware/TickBand/User/Tasks/Src/user_SensUpdateTask.c) · [软件 I²C](../firmware/TickBand/BSP/IIC/iic_hal.c) |
| 蓝牙 | 核对 PA8 使能，再看 PA9、PA10 上的 115200 8N1 串口收发。背板第 3 页标注 KT6328A1，升级前需确认实际模块支持 SPP | [模块控制](../firmware/TickBand/BSP/KT6328/KT6328.c) · [串口](../firmware/TickBand/Core/Src/usart.c) |

**触控中断的引脚差异**　[触控头文件](../firmware/TickBand/BSP/TOUCH/CST816.h)中保留了 PB1 的中断宏，但 V2.4 核心板 U1 的 PB1 接看门狗使能，X2 第 3 脚的 `TP_INT` 仅连接上拉电阻 R5。当前驱动通过轮询读取触点。若要改用触控中断，应先核对实际板卡的走线和[看门狗配置](../firmware/TickBand/BSP/OWDG/WDOG.c)。

## 上板检查顺序

1. **供电和调试口**　对照核心板图核对电源、复位和 H4 引脚。记录 3V3 和 BAT_DET 的实际读数，并用 SWD 检查主控识别结果。
2. **屏幕和触控**　分别观察背光、复位、SPI1 时钟和数据。若显示正常但触控无响应，再看 PB4、PB6 的应答。
3. **背板传感器**　若多个器件同时无应答，优先检查共用的电源、地、上拉和 H5 第 3、4 脚。若仅一个器件异常，检查对应位号和初始化返回值。
4. **蓝牙与休眠**　记录进入 STOP 前后 `TB+VERSION` 和 `TB+STATUS` 的返回，配合 PA8 及串口波形区分模组供电、接收重启和协议解析问题。

[固件分区与烧录](build.md) · [硬件原始文件与校验](../hardware/README.md) · [设计来源与许可](../NOTICE.md)
