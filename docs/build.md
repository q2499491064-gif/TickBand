# 编译与上板检查

[返回首页](../README.md) · [硬件资料](hardware.md)

## 从源码构建

在仓库根目录执行命令。Python 脚本只用标准库。主机测试可用 MSVC 或 GCC，交叉编译使用包含 newlib-nano 的 GNU Arm Embedded 工具链，建议 13 或更新版本。

```sh
python tests/test_protocol.py
python tools/prepare.py
python tools/prepare.py --check
python tools/build.py
```

- 准备脚本只下载 [清单](../tools/dependencies.json) 中的 21 个文件。文件已存在且校验失败时会停止，避免覆盖本地修改。若已有上游源码，执行 `python tools/prepare.py --source <上游仓库根目录>` 可离线准备。
- 构建脚本读取两个 Keil 工程的 C 源文件列表、宏和头文件目录，使用 GNU 汇编启动文件与 Cortex-M4F 移植层。产物位于 `build/<目标名>/`，包括 ELF、MAP、HEX 和 BIN。
- Keil 用户完成依赖准备后打开 [TickBand_Boot](../firmware/TickBand_Boot/MDK-ARM/TickBand_Boot.uvprojx) 与 [TickBand](../firmware/TickBand/MDK-ARM/TickBand.uvprojx)。上游配置为 Arm Compiler 5.06 update 7。此路径尚未重新编译验证。CubeMX 重新生成代码后应核对向量地址、用户任务和工程文件差异。

## 分区与产物

| 区域 | 地址范围 | 容量 | GNU 构建产物 |
| --- | --- | --- | --- |
| Bootloader | `0x08000000–0x08007FFF` | 32 KiB | `build/TickBand_Boot/TickBand_Boot.hex` |
| APP 标志 | `0x08008000–0x0800BFFF` | 16 KiB | 由 Bootloader 写入 `APP FLAG` |
| APP | `0x0800C000–0x0807FFFF` | 464 KiB | `build/TickBand/TickBand.bin` |

本地用 xPack GNU Arm GCC 15.2.1 在 Windows 交叉编译。Bootloader 为 **29,868 字节**，APP 为 **412,508 字节**。脚本检查初始主栈指针、复位入口 Thumb 位、复位地址范围和镜像容量。不同工具链的体积可能不同。

[主机测试](../tests/test_protocol.py) 编译实际 C 解析器，校验两个命令前缀、行尾、无终止符缓冲区、截断帧、非法时间和空指针。日历测试遍历 2000 至 2099 年、月份 0 至 13、日号 0 至 32，共 46,200 组，和 Python 日历逐项比对，其中 36,525 组有效。测试没有模拟串口时序或运行 FreeRTOS。

## 实机验证清单

以下步骤尚待实机执行。先确认板型和接线，保留原固件及可用的 SWD 恢复途径。当前升级方案使用单一 APP 区，下载开始时会清除旧标志，断电或传输失败后可能需要重新进入升级菜单。

1. 通过 SWD 写入 Bootloader 的 HEX。按住 KEY1 再上电，确认进入 IAP 菜单。
2. 连接蓝牙串口，使用 115200、8N1。菜单选择 `1`，等候接收提示后通过 Ymodem 发送 **TickBand.bin**。确认编程完成和 APP 标志写入均成功，再重启。仅写 APP 数据并不能建立启动标志。
3. 核对启动页和关于页版本。发送 `TB`、`TB+VERSION` 和 `TB+STATUS`，记录响应。
4. 分别测试同步关闭、闰日和无效日期。用 `TB+ST=20270229120000` 验证非法日期不会改变 RTC，拒收次数应增加。
5. 测试熄屏、STOP 和按键唤醒，重复查询串口状态。分别在唤醒前后记录电流、串口错误、任务栈余量和最低剩余堆。
6. 检查环境页面和心率页面采样，确认无有效数据时串口显示 `N/A`。记录板型、工具链与实际结果。

[上游烧录说明](https://no-chicken.com/content/OV-Watch/2.如何烧录.html) 展示的是原项目及其文件名。这里的工程应使用同一版本构建的两个镜像。
