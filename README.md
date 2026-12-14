# Portrait Layer Lab

面向 Windows 和 NVIDIA 显卡的单张立绘拆层工作流。从透明 PNG 生成分层 PSD、整画布透明 PNG、图层清单和带侧边栏的本地预览，支持逐角色校正后的数据检查与回传。

公开仓库维护通用工具、可复现配置和制作规范。原画、权重、角色专用遮罩、精修脚本、成品及 Unity 工程由使用者单独保管。模型输出需要检查遮挡和补底，不保证每个角色有固定层数。

## 新电脑快速开始

在可写的非系统盘准备至少约 45 GB 空间。需要 Git、64 位 Python 3.12（含 py 启动器）、PowerShell 7、curl.exe 和兼容 PyTorch cu128 的 NVIDIA 驱动。验证基线为 RTX 3060 12 GB、32 GB 内存。其他设备请先核实兼容性。

~~~powershell
git clone https://github.com/saylon147/portrait-layer-lab.git
Set-Location portrait-layer-lab
. .\paths.ps1
.\Bootstrap.ps1
~~~

首次联网访问 Hugging Face、PyPI 和 PyTorch 下载源。脚本检查本机资源，建立 assets 和 runs，获取锁定版本的模型与深度权重（约 13.43 GB），创建本地 env，安装依赖并检查权重、导入和 CUDA。看到 `See-through environment and weights OK.` 表示环境检查通过。已配置的电脑可用 `.\Bootstrap.ps1 -CheckOnly`，不会下载或安装。

### 让 Codex 接手

克隆后在该目录打开 Codex，发送以下指令。

> 阅读 AGENTS.md、README.md 和使用说明.md。先核实本机硬件、磁盘、权限和 Python，按 Bootstrap.ps1 配置并验证环境。不要上传原画。已有环境先用 -CheckOnly。按 handoff/README.md 处理本批指定素材，使用新的输出目录。没有输入时停在环境验证，报告结果。发现共用工具或新需求问题时按 Request 流程交给负责人。

### 拆分一张立绘

将有权处理的透明 PNG 放在本机 assets 下，替换示例文件名。每次使用新输出目录。

~~~powershell
. .\paths.ps1
.\Run.ps1 -ImagePath '.\assets\CH001.png' -Size 1280 -Output '.\runs\CH001\P01\auto_001'
~~~

打开输出目录的 Preview.html。检查手指、道具、发丝、衣缝和被遮挡区域。保留自动版，另存校正版 PSD，再用 review.py 导出。parts 已经对齐，合成时勿重复加偏移。未放入本地原画时没有可运行的默认示例。

## 制作与交付

- [使用说明](使用说明.md) · [角色制作流程](handoff/01-制作流程.md) · [实战与验收](handoff/02-案例与验收.md)
- [制作端交接](handoff/README.md) · [数据校验和打包](handoff/03-数据交付.md) · [Request](handoff/04-Request.md)

制作端只交付数据。负责人决定共用工具变更、最终验收和 Unity 对接。**这是公开仓库**，真实任务单、带图 Request、角色交付单和日志通过双方约定的私有渠道交换。不要将它们发到公开 Issue 或提交到 Git。实际工作文件放入 runs，模板保留空白。

## 来源与范围

- 本地推理模块取自 [qingkong151/see-through-live2d](https://github.com/qingkong151/see-through-live2d/tree/e4cb250dc69defe6f982168dab684aa461552b5b) 的 repo/common 对应源码，保留[上游 Apache 2.0 许可](repo/LICENSE)。本仓库仅保留命令行流程所需的源码与配置，调度器改用本地 aux_model。
- 调度器配置来源为 [juggernautXL_version6Rundiffusion](https://huggingface.co/frankjoshua/juggernautXL_version6Rundiffusion/blob/main/scheduler/scheduler_config.json)。
- [LayerDiff 3D](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) 与 [Marigold](https://huggingface.co/layerdifforg/seethroughv0.0.1_marigold) 的下载版本由两个 *-info.json 指定。使用前查看各自模型卡和授权条件。仓库不分发权重。
