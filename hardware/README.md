# TickBand 硬件工程

[项目首页](../README.md) · [板间接口与调试](../docs/hardware.md) · [元件位号](components.csv) · [引脚网络](nets.csv)

核心板集成 STM32F411、供电、充电、EEPROM 和显示接口。背板集成运动、环境、心率传感器与蓝牙电路。两块板通过 9 个焊接点传递电源、控制信号、I²C 和串口数据。

<p align="center">
  <img src="../docs/images/board.png" width="560" alt="主板、显示屏与连接排线">
</p>

## 工程与制板文件

| 板卡 | 在线查看原理图 | 裸板加工文件 |
| --- | --- | --- |
| Core 核心板 | [核心板 PDF · 1 页](drawings/TickBand-Core-2026.pdf) | [Core Gerber ZIP](gerber/Gerber_Core_2024-05-26.zip?raw=true) |
| Back 背板 | [背板 PDF · 3 页](drawings/TickBand-Back-2026.pdf) | [Back Gerber ZIP](gerber/Gerber_Back_2024-05-26.zip?raw=true) |

[下载立创 EDA 专业版工程](eda/OV-Watch_V2.4_LCProject_2024-05-25.epro?raw=true)　·　[校验值](SHA256SUMS)

一个 `.epro` 工程包含 `Board_Core` 和 `Board_Back` 两份 PCB 布局，以及核心板、传感器、充电盘和蓝牙四张原理图。两包 Gerber 分别对应两块 PCB，均包含顶底铜层、板框和钻孔文件。下载后请先查看包内的制板说明。

图框中的 `Ref.` 表示作品集参考日期，`Orig. Date` 是原设计的创建日期。可对照原始图纸 [Core](schematics/SCH_Core_2024-05-26.pdf) 和 [Back](schematics/SCH_Back_2024-05-26.pdf)。

## 怎样从位号查到信号

以蓝牙接收为例。在[引脚网络表](nets.csv)查找 `USART1_RX`，可以看到主控 U1 的 31 脚与 H5 的 8 脚同网。再查背板 `BLE_TX`，可以找到 H2 的 8 脚和串联电阻 R23。最后对照[背板第 3 页](drawings/TickBand-Back-2026.pdf)与[串口初始化](../firmware/TickBand/Core/Src/usart.c)，核对信号方向。

[元件表](components.csv)按板名和位号列出 119 个 PCB 位置，含图纸标注及封装。两板的位号可以重复，查询时需先选板名。标注 `NC` 的位置保留在表中，表内数量不能直接用作采购数量。

## 文件检查

在仓库根目录运行 `python tools/hardware.py` 即可离线核对 5 份原始文件、Gerber 包内关键层、两板连接器和 CSV 内容。使用 `python tools/hardware.py --write` 可重新导出两份 CSV。脚本读取工程中的网络记录，不执行 PCB 电气规则检查，也不能验证实际焊接质量。

硬件使用 Kingham Xu（No-Chicken）的 OV-Watch V2.4 设计。原始图纸、工程和加工包保留原名及署名，来源和许可见 [NOTICE](../NOTICE.md)。
