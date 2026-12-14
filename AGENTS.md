# SeeThroughLab 开发交接

这是 Windows 本地运行的单张二次元立绘拆层工具。用户希望继续改善拆件质量，导出分层 PSD 和对齐的 PNG。本次迁移只含拆图部分。请用中文沟通。不要假设公司电脑也有原来的盘符、Python 路径或显卡。

## GitHub 克隆后的优先流程

- 先读 README.md、《使用说明.md》和 handoff/README.md。公开仓库不含历史输出、样例原图或角色专用脚本。以下旧案例仅为参考，不要尝试在克隆目录寻找或重建历史角色。
- 新机从根目录执行 `. .\paths.ps1`，先检查设备、空间与写权限。新环境用 `.\Bootstrap.ps1`，已配置环境用 `.\Bootstrap.ps1 -CheckOnly`。配置完成后若没有用户提供的立绘，报告环境检查结果即可。
- 制作范围到数据验收与交付。只处理指定素材，保留原版，不上传原画，不使用 ImageGen。专用代码、任务单和证据存入 runs 下的角色目录。遇到新需求按 handoff/04-Request.md 通过私有渠道提交给负责人，不自行修改公共约定或接入 Unity。
- 公开仓库禁止提交业务素材、生成结果、账号凭据、缓存、虚拟环境和模型。不要覆盖 .gitignore 排除规则来添加这些文件。

## 新机器第一步

- 先读《使用说明.md》。仅检查已有成果无需安装。若要做推理，先检查 py -3.12 -V、nvidia-smi、可用内存、磁盘和工作目录写入权限。
- 用户要求尽量不占 C 盘。建议在非系统盘解压。PowerShell 每次新会话先在项目根目录执行 `. .\paths.ps1`，再调用本地环境。它把 pip、uv、HF、CUDA、TEMP 等缓存放在项目内，只影响当前进程。不要复制旧 venv 或更改系统级环境变量。
- 压缩包不含约 13.43 GB 的 model 和 depth。先检查是否已另行复制到根目录。缺失时可用 `py -3.12 .\get.py` 从 Hugging Face 下载。使用两个 *-info.json 记录的版本。已有文件会跳过，检查输出中的 FAIL 并用 Setup.ps1 校验。不需要上传立绘。
- `.\Setup.ps1` 联网重建 Python 环境，检查依赖、模型大小、权重哈希和 CUDA。已有 env 可执行 `.\Setup.ps1 -CheckOnly`。该迁移脚本已做语法和本机依赖清单检查，未在公司电脑实测。若 GPU 不支持对应 CUDA 版本，先说明差异，再按实际硬件调整。
- 新图推理使用 `.\Run.ps1 -ImagePath '.\Silver.png' -Size 1280 -Output '.\runs\Test01'`，换成新的输出目录。先保留原始示例和校正版。只需要重建预览可运行 `.\env\Scripts\python.exe review.py .\runs\Test01`。不要用 Silver 的人工轮廓批量套其他角色。

## 已验证的基线

- 上游 https://github.com/qingkong151/see-through-live2d ，提交 e4cb250dc69defe6f982168dab684aa461552b5b。本包为源码快照，不含 Git 历史。保留 repo/common/modules/layerdiffuse/diffusers_kdiffusion_sdxl.py 中调度器引用 ../aux_model 的离线修正。run.py 会切换工作目录到 repo。
- 原机 Windows、RTX 3060 12GB、32GB RAM、Python 3.12.2、torch 2.8.0+cu128、torchvision 0.23.0+cu128。Silver.png 输入 1086×1448，方画布 1280，深度 768，30 步，seed 42，BF16 group offload。分进程完成 layers、depth、psd 和 preview，约 16 分钟，显卡总占用曾接近 12 GB。显存不足可先尝试 1024。
- runs/Silver/Silver.psd 是模型自动输出的 21 层。runs/Silver/Adjusted/Silver.psd 为 25 层人工校正版。两套目录均有 Preview.html、Compare.png、Parts.png、parts/ 和 layers.json。实际验证了 PSD 可重读、对应图层非空和画布尺寸。layers.json 从底到顶，PNG 是已放回原位的整画布，不要再偏移一次。
- Cut.cs 是人工坐标和颜色规则的分割脚本，silver_order.py 修正层序，review.py 从 PSD 导出并检查。重建校正版的编译和运行命令见使用说明。自动输出中前发落在脸后，直接移到最前又挡住躯干，头饰顶端被截断。校正版对长发、肩前卷发、头饰、耳环和排序做了专项修正。
- 下一步优先比较两套 Compare.png，检查隐藏刘海后残留的额头阴影、未补足的虹膜上下缘、脸颊和卷发接缝。若目标是通用化，再用不同立绘验证自动分层和顺序修复。新模型尚未绑定。不要把示例的 25 层误当成每张图自动保证的输出。
