# TickBand · 来源与许可

TickBand 由 [@q2499491064-gif](https://github.com/q2499491064-gif) 维护，基于 Kingham Xu（No-Chicken）及贡献者的 [OV-Watch](https://github.com/No-Chicken/OV-Watch/tree/9b5806531214b50e4d039498f875b0f1b48808ed) 固件 2.4.5 整理。原硬件设计、基础驱动、应用界面与升级框架归原项目及相应贡献者。根目录保留上游 [GNU GPL v3](LICENSE) 全文，TickBand 的修改按同一许可发布。第三方组件保留各自的版权和许可。

2026-12-30 导入上游 Software 下的 OV_Watch、IAP_F411 两个工程，分别放在 firmware/TickBand、firmware/TickBand_Boot。保留源码及 Keil、CubeMX 配置，排除调试记录、历史构建产物、未使用的二进制库、桌面模拟器、独立字体文件和未启用的 SimSun 字模。未收录上游结构文件和预编译固件。

## 硬件与图纸

2026-12-30 将同一提交中 `Hardware` 目录下的 OV-Watch V2.4 原理图、立创 EDA 工程和两份 Gerber 压缩包收录到 [硬件目录](hardware/README.md)。这 5 份文件保留原始内容，见 [SHA-256 校验值](hardware/SHA256SUMS)。[元件表](hardware/components.csv)和[网络表](hardware/nets.csv)由[导出脚本](tools/hardware.py)从工程提取。

[展示版图纸](hardware/drawings)仅调整标题栏和文档信息，保留原电路与已有的绘图、审核署名。`Maintainer` 指 TickBand 项目维护者。`Create Date` 和 `Update Date` 中标注 `Ref.` 的 2026-09-08、2026-09-15 为作品集示例日期，实际整理日期为 2026-12-30。`Orig. Date` 记录原图创建日期 2023-07-01。

参考资料包括 [OV-Watch 手册](https://no-chicken.com/content/OV-Watch/intro.html)、[烧录说明](https://no-chicken.com/content/OV-Watch/2.如何烧录.html)和[立创开源硬件页面](https://oshwhub.com/no_chicken/zhi-neng-shou-biao-OV-Watch_V2.2)。硬件文件版本以本仓库所附工程为准。

## 固件与第三方组件

- ST HAL、CMSIS 的许可证位于各工程 Drivers 下。FreeRTOS 10.3.1 的许可见 [Source/LICENSE](firmware/TickBand/Middlewares/Third_Party/FreeRTOS/Source/LICENSE)。
- LVGL 8.2.0 的 [MIT 许可](firmware/TickBand/Middlewares/LVGL/GUI/lvgl/LICENCE.txt) 取自 [对应版本](https://github.com/lvgl/lvgl/blob/v8.2.0/LICENCE.txt)。
- InvenSense eMPL 的文件头引用单独许可，部分移植代码标注仅限学习。上游生成的中文字模与图标也涉及独立素材。仓库只记录这些文件的路径和校验值，未将它们重新授权或收录到 Git。使用前请核实相应授权，尤其是分发固件或商用时。
- GNU 构建使用 ST [cmsis-device-f4 v2.6.9 的启动文件](https://github.com/STMicroelectronics/cmsis-device-f4/blob/v2.6.9/Source/Templates/gcc/startup_stm32f411xe.s) 和 [FreeRTOS-Kernel V10.3.1 的 Cortex-M4F 移植](https://github.com/FreeRTOS/FreeRTOS-Kernel/tree/V10.3.1-kernel-only/portable/GCC/ARM_CM4F)。许可见 [ST LICENSE](firmware/gcc/LICENSE.md) 和移植文件头。
